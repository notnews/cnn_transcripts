"""Extract the three-show metadata from local Dataverse CSVs and Stanford video IDs."""

import argparse
import csv
import gzip
import json
import re
import shutil
import sys
from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path

from cnn_transcripts.calendar_coverage import build, read, write
from cnn_transcripts.coverage import CODES, local_start, page_metadata
from cnn_transcripts.parsers import parse_index, parse_transcript

LABELS = {
    "Anderson Cooper 360": "acd",
    "Erin Burnett OutFront": "ebo",
    "OutFront": "ebo",
    "CNN Tonight": "cnnt",
    "Don Lemon Tonight": "cnnt",
}
ROUTE = re.compile(r"/show/(\w+)/date/(\d{4}-\d\d-\d\d)/segment/(\d+)$")
LEGACY = re.compile(r"/TRANSCRIPTS/(\d\d)(\d\d)/(\d{1,2})/(\w+)\.(\d+)\.html$")


def identity(url):
    """Preserve the source code and segment, including parallel aliases."""
    if m := ROUTE.search(url):
        return m[2], m[1], m[3]
    if m := LEGACY.search(url):
        return date(2000 + int(m[1]), int(m[2]), int(m[3])).isoformat(), m[4], m[5]
    return None


def extract(source, dest):
    """Cache page metadata without retaining any dialogue."""
    csv.field_size_limit(sys.maxsize)
    records = []
    with gzip.open(source, "rt", newline="", errors="replace") as f:
        for row in csv.DictReader(f):
            key = identity(row["url"])
            if not key or key[1] not in CODES or not "2010" <= key[0] < "2025":
                continue
            words, notice = page_metadata(row)
            records.append({"url": row["url"], "words": words, "notice": int(notice)})
    write(dest, records)


def page_table(root):
    """Collapse repeated URLs only when the fields used for coverage agree."""
    pages = {}
    for i in range(5, 9):
        for row in read(root / f"{i}.csv"):
            key = identity(row["url"])
            if not key or key[1] not in CODES:
                continue
            day, code, segment = key
            status = "text" if int(row["words"]) else "empty"
            if int(row["notice"]):
                status = "notice"
            if key in pages:
                prior = pages[key]
                if (prior["words"], prior["status"]) != (row["words"], status):
                    raise ValueError(key)
                prior["occurrences"] += 1
                prior["sources"] = sorted({*prior["sources"], i})
            else:
                pages[key] = {
                    "date": day,
                    "show": CODES[code],
                    "code": code,
                    "segment": segment,
                    "url": row["url"],
                    "words": row["words"],
                    "status": status,
                    "occurrences": 1,
                    "sources": [i],
                }
    for row in pages.values():
        row["sources"] = "|".join(map(str, row["sources"]))
    return [pages[k] for k in sorted(pages)]


def recording_table(source):
    """Keep all CNN starts, so other programs and unavailable days stay distinct."""
    rows = []
    with gzip.open(source, "rt", newline="") as f:
        for row in csv.DictReader(f):
            if row["channel"] != "CNN":
                continue
            start = local_start(row["name"])
            if 2010 <= start.year <= 2024:
                rows.append(
                    {
                        "date": start.date().isoformat(),
                        "time_et": start.strftime("%H:%M"),
                        "show": LABELS.get(row["show"], ""),
                        "label": row["show"],
                        "identifier": row["name"],
                    }
                )
    return sorted(rows, key=lambda r: r["identifier"])


def index_table(root):
    """Report an unknown index by omitting days without any same-day links."""
    results = {}
    for folder in [
        root / "indexes",
        root / "july",
        root.parent / "coverage-pilot" / "cnn",
    ]:
        for path in sorted(folder.glob("20??.??.??.html")):
            day = path.stem.replace(".", "-")
            links = parse_index(
                path.read_text(errors="replace"), "https://transcripts.cnn.com/"
            )
            keys = [key for url in links if (key := identity(url)) and key[0] == day]
            if keys:
                counts = Counter(CODES.get(k[1]) for k in keys)
                for show in set(CODES.values()):
                    results[day, show] = {
                        "date": day,
                        "show": show,
                        "links": counts[show],
                    }
    return [results[k] for k in sorted(results)]


def corrections(root, pages):
    """Save full text privately and retain a public-facing metadata ledger."""
    checks = []
    originals = {identity(p["url"]): p for p in pages}
    with (root / "recovered.jsonl").open("w") as out:
        for path in sorted((root / "rechecks").glob("*.html")):
            url = "https://transcripts.cnn.com/show/" + path.stem.replace("_", "/")
            day, code, segment = identity(url)
            original = originals.get((day, code, segment))
            page = parse_transcript(
                path.read_text(errors="replace"),
                url,
                datetime.fromtimestamp(path.stat().st_mtime, UTC),
            )
            if str(page.aired_date) != day:
                raise ValueError(url)
            old = original["words"] if original else ""
            recovered = not int(old or 0) and page.wordcount >= 300
            if recovered:
                out.write(json.dumps(page.to_record()) + "\n")
            checks.append(
                {
                    "date": day,
                    "show": CODES.get(code, ""),
                    "url": url,
                    "old_words": old,
                    "current_words": page.wordcount,
                    "recovered": int(recovered),
                }
            )
    return checks


def main():
    """Rebuild metadata and join it to the historical calendar."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/calendar"))
    parser.add_argument("--videos", type=Path, required=True)
    parser.add_argument("--sources", type=Path, nargs=4)
    args = parser.parse_args()
    root = args.root
    dest = root / "release"
    dest.mkdir(parents=True, exist_ok=True)
    if args.sources:
        for i, source in enumerate(args.sources, 5):
            extract(source, root / f"{i}.csv")
    for name in ["periods.csv", "calendar_coverage.py"]:
        shutil.copyfile(Path(__file__).with_name(name), dest / name)
    pages = page_table(root)
    write(dest / "pages.csv", pages)
    write(dest / "recordings.csv", recording_table(args.videos))
    write(dest / "indexes.csv", index_table(root))
    write(dest / "rechecks.csv", corrections(root, pages))
    pilot = root.parent / "coverage-pilot"
    evidence = {(r["file"], int(r["number"])): r for r in read(pilot / "evidence.csv")}
    with (pilot / "supplement.jsonl").open() as f:
        supplemental = [json.loads(line) for line in f]
    added = [
        {
            "date": r["date"],
            "show": r["code"],
            "corrected": int(r["date"] != r["printed_date"]),
            **evidence[r["file"], r["number"]],
        }
        for r in supplemental
    ]
    write(dest / "supplement.csv", added)
    build(dest)


if __name__ == "__main__":
    main()
