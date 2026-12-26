"""Reconcile all eight CNN V6 exports against the published source index.

Run .venv/bin/python -m cnn_transcripts.inventory with the eight source
archives and cnn-audit.zip in data/zenodo and the revision 2 coverage ZIP in
data/calendar. Both outputs in data/zenodo are restricted research metadata.

cnn-rows.csv.gz preserves all 336,902 original positions. Join source and row
(one-based after the header) one to one to cnn-index.csv.gz. The URL supplies
url_date, code and segment as strings. A blank triple means no recognized key.
source_date retains the CSV components including sentinel dates. date_check
reports agree, different or no_key without correcting dates. words counts
whitespace-separated tokens. A notice has fewer than 100 tokens and DID NOT
AIR in the subhead or first 200 body characters. This takes precedence over
blank. Nonempty is a screening category, not verified dialogue. text_sha256
is blank for empty text. same_text_as points to the first matching nonblank
field and does not establish duplicate broadcasts.

cnn-evening.csv preserves the 9,845 scheduled weekday keys (date, show) and
the original revision 2 columns. matching_ids limits recording_ids to matching
program starts in the scheduled Eastern hour(s), separated by pipes. Count a
date as represented only for evidence original or restored. Of other dates,
recording_lead takes priority over notice_only, then other_label and finally
no_matching_start. The original status retains notice conflicts. Commercial
references and recording labels do not provide text in this calculation.
"""

import csv
import gzip
import hashlib
import io
import json
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile

from cnn_transcripts.calendar_coverage import schedule, write
from cnn_transcripts.coverage import CODES, page_metadata
from cnn_transcripts.prepare_calendar import identity

ROOT = Path("data/zenodo")
SIZES = (7017, 21381, 35269, 2343, 101336, 23536, 102458, 43562)


@contextmanager
def source_rows(path):
    """Stream the original CSV without staging a large decompressed copy."""
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
            yield csv.DictReader(stream)
        return
    executable = shutil.which("7z")
    if not executable:
        raise FileNotFoundError("Install 7-Zip to read the original CNN archives")
    with subprocess.Popen(  # noqa: S603
        [executable, "x", "-so", str(path)], stdout=subprocess.PIPE
    ) as proc:
        if proc.stdout is None:
            raise RuntimeError(path)
        with io.TextIOWrapper(proc.stdout, encoding="utf-8-sig", newline="") as stream:
            yield csv.DictReader(stream)
        if proc.wait():
            raise ValueError(f"Could not decompress {path}")


def inspect_row(name, number, row, index):
    """Require one identical index observation for each source position."""
    body = row["text"] or ""
    digest = hashlib.sha256(body.encode()).hexdigest() if body.strip() else ""
    day = "-".join(row[k].zfill(2) for k in ("year", "month", "date"))
    expected = (name, str(number), row["url"], day, digest)
    actual = tuple(
        index[k] for k in ("source", "row", "url_or_id", "source_date", "text_sha256")
    )
    if actual != expected:
        raise ValueError(f"Index mismatch at {name} row {number}")
    key = identity(row["url"])
    words, notice = page_metadata(row)
    status = "notice" if notice else "nonempty" if words else "blank"
    return {
        "source": name,
        "row": number,
        "url_date": key[0] if key else "",
        "code": key[1] if key else "",
        "segment": key[2] if key else "",
        "source_date": day,
        "date_check": ("agree" if day == key[0] else "different") if key else "no_key",
        "status": status,
        "words": words,
        "text_sha256": digest,
        "same_text_as": index["same_text_as"],
    }


def audit(root=ROOT):
    """Stop on missing, extra or reordered rows and preserve the previous output."""
    csv.field_size_limit(sys.maxsize)
    dest = root / "cnn-rows.csv.gz"
    tmp = dest.with_suffix(".part")
    with (
        ZipFile(root / "cnn-audit.zip") as archive,
        archive.open("cnn-index.csv.gz") as raw,
        gzip.open(raw, "rt", newline="") as stream,
        gzip.open(tmp, "wt", newline="", compresslevel=2) as out,
    ):
        index = csv.DictReader(stream)
        writer = None
        for i, count in enumerate(SIZES, 1):
            name = f"cnn-{i}.7z" if i <= 6 else f"cnn-{i}.csv.gz"
            n = 0
            with source_rows(root / name) as rows:
                for n, row in enumerate(rows, 1):
                    result = inspect_row(name, n, row, next(index))
                    if writer is None:
                        writer = csv.DictWriter(out, fieldnames=list(result))
                        writer.writeheader()
                    writer.writerow(result)
            if n != count:
                raise ValueError(f"{name} has {n} rows, expected {count}")
        if next(index, None) is not None:
            raise ValueError("Unmatched index records")
    tmp.replace(dest)


def gap_reason(row):
    """Classify evidence on a scheduled date without inferring a preemption."""
    if row["status"] == "represented":
        return "original"
    if row["restored"] == "1":
        return "restored"
    if row["slot"] == "same_show":
        return "recording_lead"
    if row["status"] == "notice":
        return "notice_only"
    if row["slot"] == "other_label":
        return "other_label"
    return "no_matching_start"


def evening(root=ROOT, calendar=Path("data/calendar")):
    """Retain every V6 weekday, checking recoveries against the actual CNN pages."""
    with ZipFile(root / "cnn-audit.zip") as archive:
        recovered = set()
        for line in archive.read("recovered.jsonl").splitlines():
            page = json.loads(line)
            day, code, _ = identity(page["url"])
            words, notice = page_metadata(page)
            if code in CODES and words and not notice:
                recovered.add((day, CODES[code]))
    with ZipFile(calendar / "CNN-coverage-2010-2024-revision-2.zip") as archive:

        def table(name):
            return csv.DictReader(io.StringIO(archive.read(name).decode()))

        expected = schedule(table("periods.csv"))
        records = {r["identifier"]: r for r in table("recordings.csv")}
        rows = list(table("coverage.csv"))
    if len(rows) != len(expected) or len(rows) != 9845:
        raise ValueError("Unexpected number of scheduled dates")
    for row in rows:
        key = row["date"], row["show"]
        program, hours = expected.pop(key)
        if (program, hours) != (row["program"], row["hours_et"]):
            raise ValueError(f"Schedule mismatch at {key}")
        restored = key in recovered and row["status"] != "represented"
        if restored != (row["restored"] == "1"):
            raise ValueError(f"Unexpected recovery at {key}")
        ids = [
            i
            for i in row["recording_ids"].split("|")
            if i
            and records[i]["show"] == row["show"]
            and records[i]["date"] == row["date"]
            and records[i]["time_et"][:2] in hours.split("|")
        ]
        if bool(ids) != (row["slot"] == "same_show"):
            raise ValueError(f"Recording mismatch at {key}")
        row["matching_ids"] = "|".join(ids)
        row["evidence"] = gap_reason(row)
    write(root / "cnn-evening.csv", rows)


if __name__ == "__main__":
    evening()
    audit()
