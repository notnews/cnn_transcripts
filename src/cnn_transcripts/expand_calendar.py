"""Add scheduled series to the CNN V6 evening calendar through 2024.

The extra schedules are day-level proxies. Repeats, exceptional airings and
preemptions remain in the denominator on regular dates. Date-bounded aliases
keep earlier Capital Gang pages out of The Lead. Code alone cannot prove a feed.
"""

import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from zipfile import ZipFile

import pyarrow.parquet as pq

from cnn_transcripts.calendar_coverage import page_status, read, write
from cnn_transcripts.coverage import CODES, page_metadata
from cnn_transcripts.inventory import ROOT
from cnn_transcripts.prepare_calendar import identity


def additional_dates(rules):
    """Build a unique mapping from date and eligible page code to program."""
    schedule = {}
    aliases = {}
    for rule in rules:
        day = date.fromisoformat(rule["start"])
        end = date.fromisoformat(rule["end"])
        days = {"weekday": range(5), "sunday": [6]}[rule["days"]]
        if day > end or not rule["source"].startswith("https://"):
            raise ValueError(rule)
        while day <= end:
            if day.weekday() in days:
                key = day.isoformat(), rule["show"]
                if key in schedule:
                    raise ValueError(key)
                schedule[key] = rule["program"]
                for code in rule["codes"].split("|"):
                    page = day.isoformat(), code
                    if page in aliases:
                        raise ValueError(page)
                    aliases[page] = key
            day += timedelta(days=1)
    return schedule, aliases


def expand(evening, rules, rows):
    """Preserve the V6 denominator and count each additional show-date once."""
    schedule, aliases = additional_dates(rules)
    pages = defaultdict(dict)
    for r in rows:
        lookup = r["url_date"], r["code"]
        if lookup not in aliases:
            continue
        group = pages[aliases[lookup]]
        key = r["code"], r["segment"]
        status = {"nonempty": "text", "notice": "notice", "blank": "empty"}[r["status"]]
        if key in group and group[key]["status"] != status:
            raise ValueError((lookup, key))
        group[key] = {"status": status}
    seen = set()
    for r in evening:
        key = r["date"], r["show"]
        if key in seen or key in schedule:
            raise ValueError(key)
        seen.add(key)
        yield {k: r[k] for k in ("date", "show", "program", "status", "restored")} | {
            "basis": "v6"
        }
    for key, program in schedule.items():
        yield {
            "date": key[0],
            "show": key[1],
            "program": program,
            "status": page_status(list(pages[key].values())),
            "restored": "0",
            "basis": "additional",
        }


# These are printed CNN headings on the recovered pages for previously empty dates.
HEADINGS = {
    "ltm": {"american morning"},
    "ldt": {"lou dobbs tonight"},
    "lkl": {"larry king live", "cnn larry king live"},
    "cg": {"the lead with jake tapper"},
    "fzgps": {"fareed zakaria gps"},
    "acd": {"anderson cooper 360 degrees"},
    "sitroom": {"the situation room"},
}


def additions(dates, records, blanks, hashes):
    """Require a blank source position and preserve ties between segments on a date."""
    eligible = {
        (r["date"], r["show"])
        for r in dates
        if r["status"] == "empty" and r["restored"] == "0"
    }
    pages = defaultdict(set)
    for item in records:
        url = item.get("url") or item["original_url"]
        key = identity(url)
        positions = item.get("positions") or [[item["source"], item["row"]]]
        if not key or any(blanks.get(tuple(pos)) != key for pos in positions):
            raise ValueError(f"Not a blank source page: {url}")
        if item["status"] != "candidate":
            continue
        page = item["page"]
        if identity(page["url"]) != key or page["aired_date"] != key[0]:
            raise ValueError(f"Wrong page or date: {url}")
        words, notice = page_metadata(page)
        if notice or not words or words != page["wordcount"]:
            raise ValueError(f"Check body: {url}")
        digest = hashlib.sha256(page["text"].encode()).hexdigest()
        if key[:2] in eligible and (page["program"] or "").strip().casefold() in (
            HEADINGS.get(key[1], set())
        ):
            pages[key[:2]].add(digest)
        hashes[digest] += 1
    return {key for key, values in pages.items() if any(hashes[h] == 1 for h in values)}


def review(dates):
    """Keep candidate dates separate from published counts."""
    hashes = Counter()
    blanks = {}
    with gzip.open(ROOT / "cnn-rows.csv.gz", "rt") as stream:
        for r in csv.DictReader(stream):
            if r["text_sha256"]:
                hashes[r["text_sha256"]] += 1
            else:
                blanks[r["source"], int(r["row"])] = (
                    r["url_date"],
                    r["code"],
                    r["segment"],
                )
    with ZipFile(ROOT / "cnn-audit.zip") as audit:
        for line in audit.read("recovered.jsonl").splitlines():
            hashes[hashlib.sha256(json.loads(line)["text"].encode()).hexdigest()] += 1
    records = []
    for filename in ("cnn-1-rechecks.jsonl", "cnn-segments.jsonl"):
        with (ROOT / filename).open() as stream:
            records.extend(map(json.loads, stream))
    added = additions(dates, records, blanks, hashes)
    for r in dates:
        r["new_candidate"] = int((r["date"], r["show"]) in added)


def count_pages(dates, rules, table):
    """Count one page per row on a scheduled date and reconcile with the audit."""
    _, aliases = additional_dates(rules)
    counts = Counter()
    for day, code in zip(
        table["url_date"].to_pylist(), table["code"].to_pylist(), strict=True
    ):
        if day and code:
            lookup = day.isoformat(), code
            key = aliases.get(lookup, (lookup[0], CODES.get(code)))
            counts[key] += 1
    for r in dates:
        key = r["date"], r["show"]
        expected = (
            r["status"] == "represented"
            or r["restored"] == "1"
            or bool(r["new_candidate"])
        )
        if bool(counts[key]) != expected:
            raise ValueError(f"Calendar and transcripts disagree: {key}")
        r["n_transcripts"] = counts[key]
        r["with_text"] = int(bool(counts[key]))


def main():
    """Summarize website evidence separately from recording labels and captions."""
    rules = list(read(Path(__file__).with_name("additional_periods.csv")))
    with gzip.open(ROOT / "cnn-rows.csv.gz", "rt", newline="") as stream:
        dates = list(
            expand(read(ROOT / "cnn-evening.csv"), rules, csv.DictReader(stream))
        )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", action="store_true")
    args = parser.parse_args()
    if args.review:
        review(dates)
        count_pages(
            dates,
            rules,
            pq.read_table(
                ROOT / "cnn-transcripts.parquet", columns=["url_date", "code"]
            ),
        )
    summary = defaultdict(Counter)
    for row in dates:
        counts = summary[row["show"]]
        counts["expected"] += 1
        if args.review:
            for field in ("new_candidate", "with_text", "n_transcripts"):
                counts[field] += row[field]
        counts["restored" if row["restored"] == "1" else row["status"]] += 1
    write(ROOT / "cnn-dates.csv", sorted(dates, key=lambda r: (r["date"], r["show"])))
    fields = ("expected", "represented", "restored", "notice", "empty", "absent")
    if args.review:
        fields += ("new_candidate", "with_text", "n_transcripts")
    write(
        ROOT / "cnn-shows.csv",
        [
            {"show": show, **{k: c[k] for k in fields}}
            for show, c in sorted(summary.items())
        ],
    )


if __name__ == "__main__":
    main()
