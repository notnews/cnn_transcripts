"""Compare original LACC CNN files to all same-date CNN pages in export 5.

Run with PYTHONPATH=../lacc and the directory containing lacc-YYYY.zip.
The local SQLite file is disposable. Each annual CSV retains one row per
original CNN .txt file, even when blank. CNN-Headline is a separate channel.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import sys
import zlib
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile
from zoneinfo import ZoneInfo

from cnn_transcripts.calendar_coverage import write
from cnn_transcripts.coverage import EASTERN, page_metadata, phrases
from cnn_transcripts.inventory import ROOT, source_rows
from cnn_transcripts.prepare_calendar import identity

PACIFIC = ZoneInfo("America/Los_Angeles")


def index_pages(path):
    """Index the only V6 export spanning the CNN caption collection."""
    tmp = path.with_suffix(".part")
    csv_file = ROOT / "cnn-5.7z"

    csv.field_size_limit(sys.maxsize)
    db = sqlite3.connect(tmp)
    try:
        db.execute("DROP TABLE IF EXISTS pages")
        db.execute("CREATE TABLE pages(day TEXT, code TEXT, number INTEGER, body BLOB)")
        with source_rows(csv_file) as rows:
            for number, row in enumerate(rows, 1):
                key = identity(row["url"])
                if not key or not "2005-01-01" <= key[0] <= "2012-03-02":
                    continue
                words, notice = page_metadata(row)
                if words and not notice:
                    db.execute(
                        "INSERT INTO pages VALUES (?,?,?,?)",
                        (
                            key[0],
                            key[1],
                            number,
                            zlib.compress(row["text"].encode(), 1),
                        ),
                    )
        if number != 101336:
            raise ValueError("Expected 101336 rows in CNN export 5")
        db.execute("CREATE INDEX dates ON pages(day)")
        db.commit()
    finally:
        db.close()
    tmp.replace(path)


def rank(body, candidates):
    """Return competing page scores without assigning a show or overwriting a title."""
    tokens = phrases(body)
    scores = sorted(
        ((len(tokens & words), n, code, len(words)) for n, code, words in candidates),
        reverse=True,
    )
    best, n, code, size = scores[0] if scores else (0, "", "", "")
    second = scores[1][0] if len(scores) > 1 else ""
    unique = best and best != second
    return {
        "phrases": len(tokens),
        "candidate_pages": len(scores),
        "best_row": n if unique else "",
        "best_code": code if unique else "",
        "page_phrases": size if unique else "",
        "shared": best if tokens and scores else "",
        "runner_up": second if tokens else "",
    }


def check_clock(local, header, top):
    """Require the Pacific filename and both header clocks to agree on the hour."""
    if not header or not top:
        return "missing"
    stamp = datetime.strptime(top[:14], "%Y%m%d%H%M%S").replace(tzinfo=UTC)
    if (
        header[:16] != local.strftime("%Y-%m-%d %H:%M")
        or not header.endswith(local.tzname())
        or stamp.astimezone(PACIFIC).strftime("%Y%m%d%H") != local.strftime("%Y%m%d%H")
    ):
        return "conflict"
    return "agree"


def cnn_member(name):
    """Require CNN in the channel field. HLN and TruTV titles can contain CNN."""
    parts = name.split("_", 3)
    return len(parts) == 4 and parts[2] == "CNN" and name.endswith(".txt")


def supplements():
    """Return the V6 recovered pages keyed by date and one-based JSONL line."""
    extra = defaultdict(list)
    with ZipFile(ROOT / "cnn-audit.zip") as audit:
        for number, line in enumerate(audit.read("recovered.jsonl").splitlines(), 1):
            page = json.loads(line)
            day, code, _ = identity(page["url"])
            if day != page["aired_date"]:
                raise ValueError(page["url"])
            extra[day].append(
                (("recovered.jsonl", number), code, phrases(page["text"]))
            )
    return extra


def candidates_on(db, day, extra):
    """Include recovered segments so adjacent hours compete for the same captions."""
    return extra.get(day, []) + [
        (("cnn-5.7z", n), code, phrases(zlib.decompress(body).decode()))
        for n, code, body in db.execute(
            "SELECT number, code, body FROM pages WHERE day=?", (day,)
        )
    ]


def match(body, candidates):
    """Keep the website file and position together."""
    scores = rank(body, candidates)
    scores["best_source"], scores["best_row"] = scores["best_row"] or ("", "")
    return scores


def annual(path, db):
    """Group by Eastern date, holding just one day's transcript phrases in memory."""
    from lacc import parse

    extra = supplements()
    days = defaultdict(list)
    with ZipFile(path) as archive:
        for entry in archive.infolist():
            name = Path(entry.filename).name
            if not cnn_member(name):
                continue
            local = datetime.strptime(name[:15], "%Y-%m-%d_%H%M").replace(
                tzinfo=PACIFIC
            )
            days[local.astimezone(EASTERN).date().isoformat()].append((entry, local))
        for day, items in sorted(days.items()):
            candidates = candidates_on(db, day, extra)
            for entry, local in items:
                info, cues = parse(Path(entry.filename).name, archive.read(entry))
                if info["channel"] != "CNN":
                    raise ValueError(entry.filename)
                body = " ".join(c["text"] for c in cues if c["text"].strip())
                yield {
                    "member": entry.filename,
                    "sha256": info["sha256"],
                    "date": day,
                    "time_et": local.astimezone(EASTERN).strftime("%H:%M"),
                    "label": info["program"],
                    "clock": check_clock(local, info["local_start"], info["top"]),
                    "nonempty_cues": info["nonempty_cues"],
                    "unparsed": info["unparsed_cues"],
                    "decode_error": int(info["decode_error"]),
                    "words": len(body.split()),
                    **match(body, candidates),
                }


def untimed(raw):
    """Keep undated CCO dialogue while excluding UCLA recorder IDs."""
    lines = []
    for line in raw.splitlines():
        if not line.startswith(b"CCO||"):
            continue
        value = line[5:].strip()
        if value and not re.fullmatch(
            rb"\d{4}-\d\d-\d\d_\d{4}_CNN_.*_\d{4}-\d\d-\d\d_\d\d:\d\d:\d\d_CNN",
            value,
        ):
            lines.append(value.decode("utf-8", errors="replace"))
    return lines


def check_sources(path, rows, db):
    """Check member identity and source word counts, then expose UCLA page hints."""
    extra = supplements()
    with ZipFile(path) as archive:
        names = set(archive.namelist())
        files = {
            n
            for n in names
            if re.fullmatch(r"\d{4}-\d\d-\d\d_\d{4}_CNN_.*\.txt", Path(n).name)
        }
        if files != {r["member"] for r in rows} or len(files) != len(rows):
            raise ValueError(f"Missing or repeated members in {path}")
        for row in rows:
            name = row["member"]
            raw = archive.read(name)
            if hashlib.sha256(raw).hexdigest() != row["sha256"]:
                raise ValueError(name)
            refs = re.findall(rb"(?m)^TPF\|([^\r\n]+)", raw)
            row["tpf"] = ";".join(ref.decode("ascii") for ref in refs)
            wc = name[:-3] + "wc"
            row["source_wc"] = int(archive.read(wc)) if wc in names else ""
            lines = untimed(raw) if int(row["unparsed"]) else []
            row["untimed_cues"] = len(lines)
            if lines:
                if int(row["nonempty_cues"]):
                    raise ValueError(f"Mixed caption formats in {name}")
                candidates = candidates_on(db, row["date"], extra)
                body = " ".join(lines)
                row.update(words=len(body.split()), **match(body, candidates))


def compare_rechecks(path, dest):
    """Score additional CNN pages separately, leaving all V6 comparisons intact."""
    from lacc import parse

    extra = defaultdict(list)
    with (ROOT / "cnn-segments.jsonl").open() as stream:
        for line_no, line in enumerate(stream, 1):
            item = json.loads(line)
            if item["status"] != "candidate":
                continue
            page = item["page"]
            day, code, _ = identity(item["url"])
            extra[day].append((line_no, code, phrases(page["text"])))
    with dest.open() as stream:
        rows = list(csv.DictReader(stream))
    with ZipFile(path) as archive:
        for row in rows:
            row.update(recheck_line="", recheck_shared="", competing_shared="")
            candidates = extra.get(row["date"])
            if not candidates or not int(row["words"]):
                continue
            raw = archive.read(row["member"])
            if hashlib.sha256(raw).hexdigest() != row["sha256"]:
                raise ValueError(row["member"])
            if int(row["untimed_cues"]):
                body = " ".join(untimed(raw))
            else:
                _, cues = parse(Path(row["member"]).name, raw)
                body = " ".join(c["text"] for c in cues if c["text"].strip())
            scores = rank(body, candidates)
            if scores["phrases"] != int(row["phrases"]):
                raise ValueError(row["member"])
            competitors = [
                int(value)
                for value in (row["shared"], scores["runner_up"])
                if value != ""
            ]
            row.update(
                recheck_line=scores["best_row"],
                recheck_shared=scores["shared"],
                competing_shared=max(competitors, default=""),
            )
    write(dest.with_suffix(".part"), rows)
    dest.with_suffix(".part").replace(dest)


def historical_label(label):
    """Approximate the old export's aggregates only, never rename a source file."""
    name = re.sub("[^A-Z]", "", label.upper())
    if name.startswith("LARRYKING"):
        return "LARRYKINGLIVE"
    if name.startswith("ANDERSONCOOPER"):
        return "ANDERSONCOOPER"
    if "JOHNKING" in name:
        return "JOHNKING"
    if name.startswith("PIERSMORGAN"):
        return "PIERSMORGANTONIGHT"
    return name


def history(directory):
    """Compare dated counts by Pacific filename day and historical show group."""
    from collections import Counter

    import pyarrow.parquet as pq

    def read_cnn(table):
        return pq.read_table(
            directory / f"{table}.parquet", filters=[("channel", "=", "CNN")]
        ).to_pylist()

    old, old_text, raw, raw_text = (Counter() for _ in range(4))
    for row in read_cnn("show_day"):
        key = str(row["day"]), row["show"]
        old[key] += row["with_text"] + row["empty"]
        old_text[key] += row["with_text"]
    labels = {show for day, show in old}
    for year in range(2006, 2013):
        with Path(f"data/lacc/cnn-{year}.csv").open() as stream:
            for row in csv.DictReader(stream):
                day = Path(row["member"]).name[:10]
                key = day, historical_label(row["label"])
                raw[key] += 1
                raw_text[key] += int(row["words"]) > 0
    other = [key for key in raw if key[1] not in labels]
    undated = [r for r in read_cnn("channel_day") if r["day"] is None]
    summary = {
        "historical_undated": sum(r["empty"] + r["with_text"] for r in undated),
        "historical_dated": old.total(),
        "historical_dated_text": old_text.total(),
        "raw": raw.total(),
        "raw_text": raw_text.total(),
        "outside_historical_labels": sum(raw[k] for k in other),
        "outside_historical_labels_text": sum(raw_text[k] for k in other),
        "historical_excess": (old - raw).total(),
        "raw_excess_within_labels": (raw - old).total() - sum(raw[k] for k in other),
        "historical_text_excess": [
            [day, show, n] for (day, show), n in (old_text - raw_text).items()
        ],
    }
    sys.stdout.write(json.dumps(summary, indent=2) + "\n")


def main():
    """Checkpoint annual comparisons and record the exact ZIP hash."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("years", nargs="*", type=int)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--rechecks", action="store_true")
    modes.add_argument("--history", action="store_true")
    args = parser.parse_args()
    if args.history:
        history(args.directory)
        return
    if args.rechecks:
        for year in args.years:
            dest = Path("data/lacc") / f"cnn-{year}.csv"
            compare_rechecks(args.directory / f"lacc-{year}.zip", dest)
        return
    index = args.directory / "cnn-pages.sqlite"
    if not index.exists():
        index_pages(index)
    db = sqlite3.connect(index)
    try:
        for year in args.years:
            path = args.directory / f"lacc-{year}.zip"
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            rows = list(annual(path, db))
            if len({r["member"] for r in rows}) != len(rows):
                raise ValueError("Duplicate ZIP members")
            dest = Path("data/lacc") / f"cnn-{year}.csv"
            dest.parent.mkdir(parents=True, exist_ok=True)
            check_sources(path, rows, db)
            if rows:
                write(dest.with_suffix(".part"), rows)
                dest.with_suffix(".part").replace(dest)
            dest.with_suffix(".sha256").write_text(f"{digest}  {path.name}\n")
    finally:
        db.close()


if __name__ == "__main__":
    main()
