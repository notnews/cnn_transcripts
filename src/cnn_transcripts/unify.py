"""Build one private CNN page table from V6 and the reviewed recovery logs."""

import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict
from datetime import date
from itertools import batched
from zipfile import ZipFile

import pyarrow as pa
import pyarrow.parquet as pq

from cnn_transcripts.convert import SCHEMA, _legacy_date, _legacy_time
from cnn_transcripts.coverage import page_metadata
from cnn_transcripts.inventory import ROOT, SIZES, source_rows
from cnn_transcripts.prepare_calendar import identity

OUTPUT = pa.schema(
    [
        *SCHEMA,
        ("source_row", pa.int32()),
        ("original_rows", pa.list_(pa.string())),
        ("url_date", pa.date32()),
        ("source_date", pa.string()),
        ("code", pa.string()),
        ("segment", pa.string()),
        ("unclear_count", pa.int32()),
        ("text_sha256", pa.string()),
        ("same_text_as_url", pa.string()),
        ("retrieved_at", pa.string()),
    ]
)
UNCLEAR = re.compile(r"\((?:INAUDIBLE|UNINTELLIGIBLE)\)", re.IGNORECASE)


def page_key(url):
    """Some 2001 URLs lack a show code. Never pool them under a null key."""
    return identity(url) or url


def corrections(root):
    """Require one dated, non-notice replacement per key."""
    with ZipFile(root / "cnn-audit.zip") as archive:
        for number, line in enumerate(archive.read("recovered.jsonl").splitlines(), 1):
            yield json.loads(line), "recovered.jsonl", number, []
    for name in ("cnn-1-rechecks.jsonl", "cnn-segments.jsonl"):
        with (root / name).open() as stream:
            for number, line in enumerate(stream, 1):
                item = json.loads(line)
                if item["status"] != "candidate":
                    continue
                page = item["page"]
                url = item.get("url") or item["original_url"]
                if identity(page["url"]) != identity(url) or not page["program"]:
                    raise ValueError(url)
                positions = item.get("positions") or [[item["source"], item["row"]]]
                yield page, name, number, [f"{f}:{n}" for f, n in positions]


def verified_air_date(raw, url, digest):
    """Apply the CNN-confirmed correction only to the exact V6 text."""
    # CNN printed February 12, 2007 at 14:00 ET when checked on 2026-12-22.
    # https://transcripts.cnn.com/show/cnr/date/2007-02-12/segment/04
    if (
        raw == date(3007, 2, 12)
        and url == "http://transcripts.cnn.com/TRANSCRIPTS/0702/12/cnr.04.html"
        and digest == "651966dda32768026a837c36fbb8f28f7c9cbd237c34b24012f4962d543f3bd8"
    ):
        return date(2007, 2, 12)
    return raw if raw and date(2000, 1, 1) <= raw <= date(2025, 3, 15) else None


def record(page, source, number, positions, first):
    """Count explicit uncertainty markers and retain cross-page repeats."""
    day, code, segment = identity(page["url"]) or (None, None, None)
    if not day and (
        match := re.search(
            r"/TRANSCRIPTS/([0-9]{2})([0-9]{2})/([0-9]{1,2})/", page["url"]
        )
    ):
        day = date(2000 + int(match[1]), int(match[2]), int(match[3])).isoformat()
    raw = page.get("aired_date")
    text = page["text"]
    digest = hashlib.sha256(text.encode()).hexdigest()
    prior = first.get(digest)
    first.setdefault(digest, page["url"])
    return dict(
        page,
        source=source,
        source_date=raw.isoformat() if raw else None,
        aired_date=verified_air_date(raw, page["url"], digest),
        source_row=number,
        original_rows=positions,
        url_date=date.fromisoformat(day) if day else None,
        code=code,
        segment=segment,
        wordcount=len(text.split()),
        unclear_count=len(UNCLEAR.findall(text)),
        text_sha256=digest,
        same_text_as_url=prior,
        retrieved_at=page.get("scraped_at"),
    )


def pages(root):
    """Use the original order and accept only whitespace differences within a key."""
    positions = defaultdict(list)
    with gzip.open(root / "cnn-index.csv.gz", "rt", newline="") as stream:
        for r in csv.DictReader(stream):
            positions[page_key(r["url_or_id"])].append(f"{r['source']}:{r['row']}")
    seen, first = {}, {}
    with gzip.open(root / "cnn-rows.csv.gz", "rt", newline="") as stream:
        index = csv.DictReader(stream)
        for i, expected in enumerate(SIZES, 1):
            name = f"cnn-{i}.7z" if i <= 6 else f"cnn-{i}.csv.gz"
            with source_rows(root / name) as rows:
                for n, r in enumerate(rows, 1):
                    meta = next(index)
                    text = r["text"] or ""
                    digest = (
                        hashlib.sha256(text.encode()).hexdigest()
                        if text.strip()
                        else ""
                    )
                    key = page_key(r["url"])
                    if (meta["source"], int(meta["row"]), meta["text_sha256"]) != (
                        name,
                        n,
                        digest,
                    ) or f"{name}:{n}" not in positions[key]:
                        raise ValueError((name, n))
                    if meta["status"] != "nonempty":
                        continue
                    if len(positions[key]) > 1:
                        normalized = hashlib.sha256(
                            " ".join(text.split()).encode()
                        ).digest()
                        if key in seen:
                            if seen[key] != normalized:
                                raise ValueError(f"Content conflict: {key}")
                            continue
                        seen[key] = normalized
                    page = {
                        "url": r["url"],
                        "program": r["program.name"] or None,
                        "subhead": r["subhead"] or None,
                        "aired_date": _legacy_date(r),
                        "aired_time": _legacy_time(r["time"]),
                        "timezone": r["timezone"] or None,
                        "uid": r["uid"],
                        "path": r["path"],
                        "text": text,
                    }
                    yield record(page, name, n, positions[key], first)
            if n != expected:
                raise ValueError(name)
        if next(index, None) is not None:
            raise ValueError("Extra index rows")
    with gzip.open(root / "cnn-rows.csv.gz", "rt") as stream:
        occupied = {
            (r["url_date"], r["code"], r["segment"])
            for r in csv.DictReader(stream)
            if r["status"] != "blank"
        }
    for page, name, n, refs in corrections(root):
        key = identity(page["url"])
        words, notice = page_metadata(page)
        if (
            not key
            or key in occupied
            or not words
            or notice
            or page["aired_date"] != key[0]
        ):
            raise ValueError((name, n, key))
        if refs and sorted(refs) != sorted(positions[key]):
            raise ValueError(refs)
        occupied.add(key)
        page["aired_date"] = date.fromisoformat(page["aired_date"])
        yield record(page, name, n, positions[key], first)


def main():
    """Stream small Parquet groups and retain any previous complete build on error."""
    dest = ROOT / "cnn-transcripts.parquet"
    tmp = dest.with_suffix(".part")
    with pq.ParquetWriter(
        tmp, OUTPUT, compression="zstd", use_dictionary=["program", "source", "code"]
    ) as writer:
        for batch in batched(pages(ROOT), 1024):
            writer.write_table(pa.Table.from_pylist(list(batch), schema=OUTPUT))
    tmp.replace(dest)


if __name__ == "__main__":
    main()
