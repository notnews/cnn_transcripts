"""Rebuild CNN evening show coverage from the companion metadata using Python 3.12+."""

import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path


def read(path):
    """Read metadata without interpreting blanks as zero."""
    with path.open(encoding="utf-8", newline="") as handle:
        yield from csv.DictReader(handle)


def write(path, rows, fields=None):
    """Use explicit fields for tables that may have no observations."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def schedule(periods):
    """Construct the denominator before looking at any observations."""
    result = {}
    for period in periods:
        day = date.fromisoformat(period["start"])
        end = date.fromisoformat(period["end"])
        if end < day:
            raise ValueError(period)
        while day <= end:
            if day.weekday() < 5:
                key = day.isoformat(), period["show"]
                if key in result:
                    raise ValueError(f"Overlapping periods: {key}")
                hours = period["friday_et" if day.weekday() == 4 else "hours_et"]
                result[key] = (period["program"], hours)
            day += timedelta(days=1)
    return result


def page_status(pages):
    """A real segment takes priority over notices for other hours."""
    counts = Counter(row["status"] for row in pages)
    if counts["text"]:
        return "represented"
    if counts["empty"]:
        return "empty"
    if counts["notice"]:
        return "notice"
    if pages:
        raise ValueError(pages)
    return "absent"


def recording_status(recorded, show, hours):
    """Separate in-slot evidence from overnight starts on the same date."""
    in_slot = [r for r in recorded if r["time_et"][:2] in hours.split("|")]
    matching = [r["time_et"] for r in recorded if r["show"] == show]
    if not recorded:
        return "no_day", [], "unknown"
    if any(r["show"] == show for r in in_slot):
        return "same_show", in_slot, "in_slot"
    timing = "none"
    if matching:
        timing = "overnight_only" if max(matching) < "06:00" else "other_hour"
    return "other_label" if in_slot else "no_start", in_slot, timing


def rates(counts):
    """Calculate all rates from counts so totals weight each show-date equally."""
    regular = counts["regular_dates"]
    adjusted = regular - counts["notice_only"]
    sensitivity = adjusted + counts["notice_same_slot"]

    def percent(numerator, denominator):
        return f"{100 * numerator / denominator:.2f}" if denominator else ""

    return {
        "adjusted_dates": adjusted,
        "adjusted_pct": percent(counts["represented"], adjusted),
        "weekday_pct": percent(counts["represented"], regular),
        "combined_adjusted_pct": percent(counts["combined"], adjusted),
        "retaining_conflicts_pct": percent(counts["represented"], sensitivity),
    }


def unique_dates(path):
    """Reject repeated show-dates where each row must be unique."""
    result = {}
    for row in read(path):
        key = row["date"], row["show"]
        if key in result:
            raise ValueError(f"Duplicate {key} in {path.name}")
        result[key] = row
    return result


def build(root):
    """Write the show-date table, exceptions, gaps and summaries."""
    calendar = schedule(read(root / "periods.csv"))
    pages = defaultdict(list)
    exceptions = []
    with (root / "pages.csv").open(encoding="utf-8", newline="") as handle:
        page_fields = next(csv.reader(handle))
    for row in read(root / "pages.csv"):
        key = row["date"], row["show"]
        if key not in calendar:
            exceptions.append(row)
        pages[key].append(row)
    starts = defaultdict(list)
    for row in read(root / "recordings.csv"):
        starts[row["date"]].append(row)
    indexed = unique_dates(root / "indexes.csv")
    additions = set(unique_dates(root / "supplement.csv"))
    repairs = {
        (r["date"], r["show"])
        for r in read(root / "rechecks.csv")
        if r["show"] and int(r["recovered"])
    }
    if additions - calendar.keys():
        raise ValueError("Supplement outside the calendar")
    rows = []
    totals = defaultdict(Counter)
    for key, (program, hours) in sorted(calendar.items()):
        day, show = key
        group = pages[key]
        state = page_status(group)
        if key in additions and (state != "absent" or key in repairs):
            raise ValueError(f"Supplement conflicts with release: {key}")
        recorded = starts[day]
        slot, in_slot, timing = recording_status(recorded, show, hours)
        same = slot == "same_show"
        restored = key in repairs and state == "empty"
        counts = {
            "restored_dates": int(restored),
            "combined": int(state == "represented" or restored or key in additions),
            "regular_dates": 1,
            "represented": int(state == "represented"),
            "absent": int(state == "absent"),
            "empty": int(state == "empty"),
            "notice_only": int(state == "notice"),
            "notice_same_slot": int(state == "notice" and same),
            "supplement": int(key in additions),
            "no_recording_day": int(not recorded),
            "same_slot": int(same),
            "represented_same_slot": int(same and state == "represented"),
        }
        rows.append(
            {
                "date": day,
                "show": show,
                "program": program,
                "hours_et": hours,
                "status": state,
                "pages": len(group),
                "text_pages": sum(r["status"] == "text" for r in group),
                "notices": sum(r["status"] == "notice" for r in group),
                "indexed_links": indexed[key]["links"] if key in indexed else "",
                "slot": slot,
                "matching_start": timing,
                "recorded_any_hour": int(timing != "none") if recorded else "",
                "recording_ids": "|".join(x["identifier"] for x in in_slot),
                "supplement": int(key in additions),
                "restored": int(restored),
            }
        )
        for year in [day[:4], "all"]:
            for label in [show, "all"]:
                totals[year, label].update(counts)
    write(root / "coverage.csv", rows)
    write(
        root / "gaps.csv",
        [r for r in rows if r["status"] != "represented"],
        list(rows[0]),
    )
    write(root / "exceptions.csv", exceptions, page_fields)
    write(
        root / "summary.csv",
        [
            dict(year=y, show=c, **counts, **rates(counts))
            for (y, c), counts in sorted(totals.items())
        ],
    )


if __name__ == "__main__":
    build(Path(__file__).resolve().parent)
