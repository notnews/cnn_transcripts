"""Rebuild the 2015 CNN weekday pilot from local, research-only inputs."""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import re
import sys
import time
from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from bs4 import BeautifulSoup

from cnn_transcripts.calendar_coverage import read
from cnn_transcripts.parsers import parse_index

EASTERN = ZoneInfo("America/New_York")
SHOWS = {
    "ebo": ("Erin Burnett OutFront", 19),
    "acd": ("Anderson Cooper 360", 20),
    "cnnt": ("CNN Tonight", 22),
}
CODES = {"ctn": "cnnt", "cton": "cnnt", **{code: code for code in SHOWS}}


def calendar():
    """Yield scheduled opportunities independently of observed pages."""
    for offset in range(365):
        day = date(2015, 1, 1) + timedelta(days=offset)
        if day.weekday() < 5:
            for code, (_, hour) in SHOWS.items():
                friday = day.weekday() == 4
                yield day.isoformat(), code, 21 if friday and code == "cnnt" else hour


def local_start(identifier: str) -> datetime:
    """Interpret the recording identifier in UTC, including daylight saving."""
    return (
        datetime.strptime(identifier.split("_", 1)[1][:15], "%Y%m%d_%H%M%S")
        .replace(tzinfo=UTC)
        .astimezone(EASTERN)
    )


def inventory(release: Path, destination: Path) -> None:
    """Stream cnn-7 without loading the entire corpus into memory."""
    csv.field_size_limit(sys.maxsize)
    with (
        gzip.open(release, "rt", newline="") as source,
        destination.open("w", newline="") as out,
    ):
        writer = csv.writer(out)
        writer.writerow(["date", "code", "time", "url", "words", "notice"])
        for row in csv.DictReader(source):
            url = row["url"]
            if "/date/2015-" not in url:
                continue
            day = url.split("/date/")[1][:10]
            code = url.split("/show/")[1].split("/")[0]
            words, notice = page_metadata(row)
            writer.writerow([day, code, row["time"], url, words, int(notice)])


def phrases(text: str) -> set[tuple[str, ...]]:
    """Use the Fox project's distinct five-token phrase comparison."""
    words = re.findall("[a-z0-9]+", text.lower())
    return set(zip(*(words[i:] for i in range(5)), strict=False))


def compare(document: str, recordings: dict) -> tuple:
    """Require a unique strong match and at least one nonempty comparison."""
    tokens = phrases(document)
    scores = sorted(
        ((len(tokens & words), key) for key, words in recordings.items() if words),
        reverse=True,
    )
    first, key = scores[0] if scores else (0, "")
    second = scores[1][0] if len(scores) > 1 else None
    threshold = max(100, 0.2 * len(tokens))
    supported = second is not None and first >= threshold > second
    return len(tokens), first, second, key if supported else ""


def page_metadata(row):
    """Only short pages with an explicit notice qualify as non-airings."""
    body = row["text"] or ""
    words = len(body.split())
    lead = (row["subhead"] or "") + " " + body[:200]
    return words, words < 100 and "DID NOT AIR" in lead.upper()


def supported_day(printed: date, start: datetime, text: str) -> date | None:
    """Only accept a one-day correction corroborated by the export's MMDD ID."""
    if printed == start.date():
        return printed
    if printed - start.date() == timedelta(days=1) and re.search(
        rf"^TRANSCRIPT: {start:%m%d}\d{{2}}CN\.", text, re.MULTILINE
    ):
        return start.date()
    return None


def review(root: Path) -> dict:
    """Keep recording evidence separate from the original transcript documents."""
    recordings = {}
    for path in sorted((root / "recordings").glob("CNNW_*.html")):
        soup = BeautifulSoup(path.read_bytes(), "html.parser")
        recordings[path.stem] = phrases(
            " ".join(
                p.get_text(" ", strip=True) for p in soup.select("div.snipin.nosel")
            )
        )
    candidates = defaultdict(list)
    with (
        (root / "drive-review.jsonl").open() as source,
        (root / "evidence.csv").open("w", newline="") as out,
    ):
        writer = csv.writer(out)
        writer.writerow(
            [
                "file",
                "number",
                "printed_date",
                "printed_hour_et",
                "phrases",
                "best",
                "runner_up",
                "recording",
                "recording_start_et",
            ]
        )
        seen = set()
        for line in source:
            item = json.loads(line)
            text = item["document"]
            key = item["file"], item["number"]
            if key in seen or not text.startswith(f"{key[1]} of "):
                raise ValueError(key)
            seen.add(key)
            printed = re.search(r"\b[A-Z][a-z]+ \d{1,2}, 201[45]\b", text)
            slot = re.search(r"SHOW: (.+?) (\d{1,2}:\d{2} [AP]M)", text)
            if not printed or not slot:
                raise ValueError(key)
            day = date(*time.strptime(printed[0], "%B %d, %Y")[:3]).isoformat()
            hour = time.strptime(slot[2], "%I:%M %p").tm_hour
            n, best, second, identifier = compare(text, recordings)
            start = local_start(identifier) if identifier else None
            writer.writerow(
                [
                    *key,
                    day,
                    hour,
                    n,
                    best,
                    second,
                    identifier,
                    start.isoformat() if start else "",
                ]
            )
            if not start or start.hour != hour:
                continue
            aired = supported_day(date.fromisoformat(day), start, text)
            if not aired:
                continue
            for code, (name, _) in SHOWS.items():
                if slot[1].casefold().startswith(name.casefold()):
                    candidates[aired.isoformat(), code].append(
                        dict(item, printed_date=day, recording=identifier)
                    )
    return candidates


def build(root: Path, videos: Path) -> None:
    """Join page and recording counts to the calendar and stage supported gaps."""
    pages = defaultdict(set)
    for row in read(root / "pages-2015.csv"):
        if row["code"] in CODES and int(row["words"]) and not int(row["notice"]):
            pages[row["date"], CODES[row["code"]]].add(row["url"])
    slots = defaultdict(list)
    with gzip.open(videos, "rt", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["channel"] == "CNN" and row["name"].startswith(
                ("CNNW_2015", "CNNW_20160101")
            ):
                start = local_start(row["name"])
                slots[start.date().isoformat(), start.hour].append(row["name"])
    indexes = {}
    for path in (root / "cnn").glob("2015.*.html"):
        day = path.stem.replace(".", "-")
        links = parse_index(
            path.read_text(errors="replace"), "https://transcripts.cnn.com/"
        )
        codes = {
            CODES.get(url.split("/show/")[1].split("/")[0])
            for url in links
            if f"/date/{day}/" in url and "/show/" in url
        }
        if codes:
            indexes[day] = codes
    candidates = review(root)
    with (
        (root / "coverage-2015.csv").open("w", newline="") as out,
        (root / "supplement.jsonl").open("w") as extra,
    ):
        writer = csv.writer(out)
        writer.writerow(
            [
                "date",
                "code",
                "expected_hour_et",
                "release_pages",
                "index_lists_show",
                "recording_starts",
                "drive_additions",
                "date_corrected",
            ]
        )
        for day, code, hour in calendar():
            count = len(pages[day, code])
            additions = candidates[day, code] if not count else []
            listed = int(code in indexes[day]) if day in indexes else None
            writer.writerow(
                [
                    day,
                    code,
                    hour,
                    count,
                    listed,
                    "|".join(sorted(slots[day, hour])),
                    len(additions),
                    sum(item["printed_date"] != day for item in additions),
                ]
            )
            for item in additions:
                record = dict(item, code=code, date=day)
                extra.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    """Run the offline pilot, optionally refreshing page metadata."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/coverage-pilot"))
    parser.add_argument("--videos", type=Path, required=True)
    parser.add_argument("--release", type=Path)
    args = parser.parse_args()
    if args.release:
        inventory(args.release, args.root / "pages-2015.csv")
    build(args.root, args.videos)


if __name__ == "__main__":
    main()
