"""Test caption comparison and schedule decisions independently of private data."""

from datetime import datetime

import pytest

from cnn_transcripts.coverage import phrases
from cnn_transcripts.expand_calendar import additional_dates, expand
from cnn_transcripts.lacc_inventory import PACIFIC, check_clock, cnn_member, rank
from cnn_transcripts.recover_blanks import recover


def test_no_caption_and_no_comparison_are_not_zero_overlap():
    text = "one two three four five six"
    pages = [(4, "acd", phrases(text))]
    assert rank("", pages)["shared"] == ""
    assert rank(text, [])["shared"] == ""
    score = rank("six five four three two one", pages)
    assert score["shared"] == 0
    assert score["best_row"] == ""


def test_tied_transcripts_do_not_win_by_order():
    text = "one two three four five six"
    pages = [(2, "acd", phrases(text)), (9, "se", phrases(text))]
    match = rank(text, pages)
    assert match["shared"] == match["runner_up"] == 2
    assert match["best_row"] == match["best_code"] == ""
    match = rank(text, [pages[1], (1, "acd", phrases("one two three four five"))])
    assert match["best_code"] == "se"
    assert match["runner_up"] == 1


def test_clocks_cross_midnight_and_respect_daylight_saving():
    start = datetime(2011, 7, 1, 17, tzinfo=PACIFIC)
    assert check_clock(start, "2011-07-01 17:00 PDT", "20110702000002") == "agree"
    assert check_clock(start, "2011-07-01 17:00 PST", "20110702000002") == "conflict"
    assert check_clock(start, None, "20110702000002") == "missing"


def test_schedule_keeps_unobserved_dates_and_limits_aliases():
    rule = {
        "show": "cg",
        "start": "2013-03-18",
        "end": "2013-03-19",
        "days": "weekday",
        "program": "The Lead",
        "codes": "cg|tlwjt",
        "source": "https://example.org",
    }
    old = {
        "url_date": "2002-01-05",
        "code": "cg",
        "segment": "01",
        "status": "nonempty",
    }
    current = dict(old, url_date="2013-03-19", code="tlwjt")
    result = list(expand([], [rule], [old, current, current]))
    assert [x["status"] for x in result] == ["absent", "represented"]
    with pytest.raises(ValueError, match="2013"):
        list(expand([], [rule], [current, dict(current, status="notice")]))
    with pytest.raises(ValueError, match="2013"):
        additional_dates([rule, rule])


def test_recovery_never_fetches_an_unrelated_host():
    row = {
        "source": "cnn-1.7z",
        "row": "5",
        "url_or_id": "http://other.example/TRANSCRIPTS/0001/01/lkl.00.html",
    }
    assert recover(row, None)["status"] == "unknown_url"


def test_station_is_not_a_title_substring():
    assert cnn_member("2011-09-28_1300_CNN_Newsroom.txt")
    assert not cnn_member("2011-09-28_1300_TruTV_CNN_In_Session.txt")
    assert not cnn_member("2011-09-28_1300_HLN_CNN_News.txt")
    assert not cnn_member("2011-09-28_1300_CNN_Newsroom.wc")


def test_untimed_dialogue_excludes_recorder_stamps():
    from cnn_transcripts.lacc_inventory import untimed

    raw = (
        b"CCO||2006-10-13_0900_CNN_Your_World_Today_2006-10-13_09:00:02_CNN\n"
        b"CCO||>>> HE SPOKE HIS MIND.\nCCO||\nCC1|20061013160000|TIMED"
    )
    assert untimed(raw) == [">>> HE SPOKE HIS MIND."]


def test_recovery_is_one_date_and_repeated_text_is_not_new():
    from collections import Counter

    from cnn_transcripts.expand_calendar import additions

    dates = [{"date": "2000-01-25", "show": "lkl", "status": "empty", "restored": "0"}]
    blanks = {}
    records = []
    for n, body in enumerate(["first hour", "second hour"]):
        url = f"https://www.cnn.com/TRANSCRIPTS/0001/25/lkl.0{n}.html"
        blanks["cnn-1.7z", n + 1] = ("2000-01-25", "lkl", f"0{n}")
        records.append(
            {
                "source": "cnn-1.7z",
                "row": n + 1,
                "original_url": url,
                "status": "candidate",
                "page": {
                    "url": url,
                    "program": "Larry King Live",
                    "text": body,
                    "wordcount": 2,
                    "subhead": "Interview",
                    "aired_date": "2000-01-25",
                },
            }
        )
    assert additions(dates, records, blanks, Counter()) == {("2000-01-25", "lkl")}
    records[1]["page"]["text"] = "first hour"
    assert not additions(dates, records, blanks, Counter())
    records[1]["page"]["aired_date"] = "2000-01-26"
    with pytest.raises(ValueError, match="Wrong page"):
        additions(dates, records, blanks, Counter())


def test_recheck_rejects_redirect_to_different_segment():
    from types import SimpleNamespace

    from cnn_transcripts.recover_blanks import screen

    response = SimpleNamespace(
        url="https://transcripts.cnn.com/show/cg/date/2018-01-24/segment/02"
    )
    assert screen(response, ("2018-01-24", "cg", "01")) == {"status": "redirect"}


def test_unified_text_preserves_repeat_and_counts_markers():
    from cnn_transcripts.unify import page_key, record

    page = {
        "text": "INAUDIBLE implies (inaudible) and (UNINTELLIGIBLE)",
        "url": "https://www.cnn.com/TRANSCRIPTS/0001/03/lkl.00.html",
    }
    first = {}
    original = record(page, "a", 1, ["a:1", "b:2"], first)
    assert original["wordcount"] == 5
    assert original["unclear_count"] == 2
    assert original["same_text_as_url"] is None
    assert original["original_rows"] == ["a:1", "b:2"]
    alternate = "https://transcripts.cnn.com/show/lkl/date/2000-01-03/segment/00"
    assert page_key(alternate) == page_key(page["url"])
    other = dict(page, url=alternate[:-1] + "1")
    assert record(other, "c", 3, [], first)["same_text_as_url"] == page["url"]
    assert page_key("/0104/04/.01.html") != page_key("/0104/05/.01.html")


def test_page_count_reconciles_calendar_and_keeps_multiple_segments():
    from datetime import date

    import pyarrow as pa

    from cnn_transcripts.expand_calendar import count_pages

    day = date(2011, 3, 1)
    table = pa.table({"url_date": [day, day], "code": ["acd", "acd"]})
    row = {
        "date": str(day),
        "show": "acd",
        "status": "empty",
        "restored": "0",
        "new_candidate": 1,
    }
    count_pages([row], [], table)
    assert (row["with_text"], row["n_transcripts"]) == (1, 2)
    row["new_candidate"] = 0
    with pytest.raises(ValueError, match="disagree"):
        count_pages([row], [], table)


def test_release_dates_keep_source_and_do_not_infer_broadcast():
    from datetime import date

    from cnn_transcripts.unify import record

    page = {
        "url": "http://transcripts.cnn.com/TRANSCRIPTS/0702/12/cnr.04.html",
        "aired_date": date(3007, 2, 12),
        "text": "Newsroom",
    }
    row = record(page, "a", 1, [], {})
    assert row["source_date"] == "3007-02-12"
    assert row["aired_date"] is None
    assert row["url_date"] == date(2007, 2, 12)
    page["url"] = "http://transcripts.cnn.com/TRANSCRIPTS/0104/4/.06.html"
    row = record(page, "a", 2, [], {})
    assert row["url_date"] == date(2001, 4, 4)
    assert row["code"] is None


def test_newsroom_year_correction_is_bound_to_page_and_body():
    from datetime import date

    from cnn_transcripts.unify import verified_air_date

    url = "http://transcripts.cnn.com/TRANSCRIPTS/0702/12/cnr.04.html"
    digest = "651966dda32768026a837c36fbb8f28f7c9cbd237c34b24012f4962d543f3bd8"
    raw = date(3007, 2, 12)
    assert verified_air_date(raw, url, digest) == date(2007, 2, 12)
    assert verified_air_date(raw, url, "other") is None
    assert verified_air_date(raw, url.replace(".04", ".05"), digest) is None
    assert verified_air_date(date(2007, 2, 13), url, digest) == date(2007, 2, 13)


def test_captionless_recording_survives_comparison(tmp_path, monkeypatch):
    import sqlite3
    from contextlib import nullcontext

    from cnn_transcripts import inventory
    from cnn_transcripts.calendar_coverage import read, write

    # The archive parser is only needed for the optional recording comparison.
    pytest.importorskip("archive_news_cc")
    from cnn_transcripts import caption_evidence as ce

    monkeypatch.setattr(ce, "ROOT", tmp_path)
    monkeypatch.setattr(ce, "CALENDAR", tmp_path)
    monkeypatch.setattr(ce, "make_session", lambda **kwargs: nullcontext())
    monkeypatch.setattr(inventory, "source_rows", lambda path: nullcontext([]))
    identifier = "CNNW_20110705_020000_Test"
    write(
        tmp_path / "cnn-evening.csv",
        [{"matching_ids": identifier, "evidence": "recording_lead"}],
    )
    page = tmp_path / "notice-recordings" / (identifier + ".html")
    page.parent.mkdir()
    page.write_text("<html></html>")
    index = tmp_path / "index.db"
    db = sqlite3.connect(index)
    db.execute("CREATE TABLE pages(number,code,body,day)")
    db.close()
    ce.evidence()
    ce.compare_dates(index)
    (row,) = read(tmp_path / "cnn-archive-matches.csv")
    assert row["words"] == "0"
    assert row["text_sha256"] == row["shared"] == row["best_row"] == ""

    page.write_text('<div class="snipin nosel">changed</div>')
    with pytest.raises(ValueError, match=identifier):
        ce.compare_dates(index)
