import pytest

from cnn_transcripts.calendar_coverage import page_status, schedule
from cnn_transcripts.prepare_calendar import identity


def test_two_url_layouts_and_distinct_aliases():
    old = "http://www.cnn.com/TRANSCRIPTS/1404/5/ctn.01.html"
    new = "https://transcripts.cnn.com/show/ctn/date/2014-04-05/segment/01"
    assert identity(old) == identity(new)
    assert identity(new) != identity(new.replace("ctn", "cnnt"))


def test_calendar_keeps_holiday_and_changes_friday_slot():
    period = {
        "show": "cnnt",
        "start": "2015-01-01",
        "end": "2015-01-04",
        "hours_et": "22",
        "friday_et": "21|22",
        "program": "CNN Tonight",
    }
    assert schedule([period]) == {
        ("2015-01-01", "cnnt"): ("CNN Tonight", "22"),
        ("2015-01-02", "cnnt"): ("CNN Tonight", "21|22"),
    }
    with pytest.raises(ValueError, match="Overlapping"):
        schedule([period, period])


@pytest.mark.parametrize(
    ("statuses", "expected"),
    [
        ([], "absent"),
        (["notice", "notice"], "notice"),
        (["empty", "notice"], "empty"),
        (["notice", "text", "empty"], "represented"),
    ],
)
def test_only_text_represents_a_date(statuses, expected):
    assert page_status([{"status": s} for s in statuses]) == expected


def test_notice_sensitivity():
    from cnn_transcripts.calendar_coverage import rates

    counts = {
        "regular_dates": 9845,
        "notice_only": 372,
        "notice_same_slot": 20,
        "represented": 9070,
        "combined": 9081,
    }
    assert rates(counts) == {
        "adjusted_dates": 9473,
        "adjusted_pct": "95.75",
        "weekday_pct": "92.13",
        "combined_adjusted_pct": "95.86",
        "retaining_conflicts_pct": "95.54",
    }
    counts.update(
        regular_dates=1, notice_only=1, notice_same_slot=0, represented=0, combined=0
    )
    assert rates(counts)["adjusted_pct"] == ""


@pytest.mark.parametrize(
    ("times", "expected"),
    [
        ([], "unknown"),
        (["05:59"], "overnight_only"),
        (["02:00", "06:00"], "other_hour"),
        (["01:00", "22:00"], "in_slot"),
    ],
)
def test_timing(times, expected):
    from cnn_transcripts.calendar_coverage import recording_status

    starts = [{"show": "cnnt", "time_et": t} for t in times]
    assert recording_status(starts, "cnnt", "21|22")[2] == expected


def test_empty_release_and_duplicate_supplements(tmp_path):
    from cnn_transcripts.calendar_coverage import build, read

    (tmp_path / "periods.csv").write_text(
        "show,start,end,hours_et,friday_et,program\n"
        "acd,2020-01-01,2020-01-01,20,20,Anderson Cooper 360\n"
    )
    for name in ("pages", "recordings", "indexes", "rechecks", "supplement"):
        (tmp_path / f"{name}.csv").write_text("date,show\n")
    build(tmp_path)
    assert next(read(tmp_path / "gaps.csv"))["status"] == "absent"
    assert (tmp_path / "exceptions.csv").read_text() == "date,show\n"
    (tmp_path / "supplement.csv").write_text("date,show\n" + "2020-01-01,acd\n" * 2)
    with pytest.raises(ValueError, match="Duplicate"):
        build(tmp_path)
