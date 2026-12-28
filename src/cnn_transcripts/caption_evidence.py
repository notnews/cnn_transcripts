"""Retrieve public Archive caption evidence for unresolved CNN V6 dates."""

import argparse
import csv
import gzip
import hashlib
import time
from pathlib import Path

from archive_news_cc.fetch import (
    fetch_details_html,
    make_session,
    target_paths,
    write_atomic,
)
from archive_news_cc.parse import parse_captions

from cnn_transcripts.calendar_coverage import read, write

CALENDAR = Path("data/calendar")
ROOT = Path("data/zenodo")


def caption_digest(body):
    """Keep the inventory's empty field for a recording without captions."""
    return hashlib.sha256(body.encode()).hexdigest() if body.strip() else ""


def evidence():
    """Use saved HTML before requesting any missing recording, one at a time."""
    ids = {
        identifier
        for r in read(ROOT / "cnn-evening.csv")
        if r["evidence"] == "recording_lead"
        for identifier in r["matching_ids"].split("|")
    }
    results = []
    with make_session(timeout=60, retries=2) as session:
        for identifier in sorted(ids):
            _, cache = target_paths(identifier, CALENDAR, CALENDAR)
            candidates = [
                folder / (identifier + ".html")
                for folder in (
                    CALENDAR / "notice-recordings",
                    Path("data/coverage-pilot/recordings"),
                )
            ]
            local = next((p for p in candidates if p.is_file()), None)
            if local:
                html = local.read_bytes()
            elif cache.exists():
                html = gzip.decompress(cache.read_bytes())
            else:
                time.sleep(3)
                html = fetch_details_html(session, identifier)
                if identifier.encode() not in html:
                    raise ValueError(f"Unrecognized details page for {identifier}")
                write_atomic(cache, html, compress=True)
            body = parse_captions(html)
            digest = caption_digest(body)
            results.append(
                {
                    "identifier": identifier,
                    "source": str(local or cache),
                    "html_sha256": hashlib.sha256(html).hexdigest(),
                    "words": len(body.split()),
                    "text_sha256": digest,
                }
            )
    write(ROOT / "cnn-archive.csv", results)


def compare_dates(index):
    """Look for same-date text under other titles, retaining source row numbers."""
    import sqlite3
    import sys
    import zlib
    from collections import defaultdict

    from cnn_transcripts.coverage import local_start, page_metadata, phrases
    from cnn_transcripts.inventory import source_rows
    from cnn_transcripts.lacc_inventory import rank
    from cnn_transcripts.prepare_calendar import identity

    rows = list(read(ROOT / "cnn-archive.csv"))
    days = {local_start(r["identifier"]).date().isoformat() for r in rows}
    pages = defaultdict(dict)
    db = sqlite3.connect(index.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        for day in days:
            for n, code, body in db.execute(
                "SELECT number,code,body FROM pages WHERE day=?", (day,)
            ):
                pages[day][("cnn-5.7z", n)] = (code, zlib.decompress(body).decode())
    finally:
        db.close()
    csv.field_size_limit(sys.maxsize)
    for name in ("cnn-6.7z", "cnn-7.csv.gz", "cnn-8.csv.gz"):
        with source_rows(ROOT / name) as source:
            for number, item in enumerate(source, 1):
                key = identity(item["url"])
                if key and key[0] in days:
                    words, notice = page_metadata(item)
                    if words and not notice:
                        pages[key[0]][(name, number)] = (key[1], item["text"])
    for row in rows:
        path = Path(row["source"])
        html = path.read_bytes()
        if path.suffix == ".gz":
            html = gzip.decompress(html)
        body = parse_captions(html)
        if caption_digest(body) != row["text_sha256"]:
            raise ValueError(path)
        day = local_start(row["identifier"]).date().isoformat()
        candidates = [
            (key, code, phrases(text)) for key, (code, text) in pages[day].items()
        ]
        scores = rank(body, candidates)
        source, number = scores.pop("best_row") or ("", "")
        row.update(date=day, best_source=source, best_row=number, **scores)
    write(ROOT / "cnn-archive-matches.csv", rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare", type=Path, help="Saved CNN page SQLite index")
    args = parser.parse_args()
    if args.compare:
        compare_dates(args.compare)
    else:
        evidence()
