import csv
import gzip
import json
from datetime import date

from cnn_transcripts.coverage import (
    build,
    calendar,
    compare,
    local_start,
    phrases,
    supported_day,
)


def test_calendar_includes_holidays_and_friday_shift():
    slots = list(calendar())
    assert len({(d, c) for d, c, _ in slots}) == len(slots) == 783
    assert ("2015-01-01", "cnnt", 22) in slots
    assert ("2015-10-09", "cnnt", 21) in slots
    assert all(date.fromisoformat(d).weekday() < 5 for d, _, _ in slots)


def test_recording_date_and_identifier_must_agree_for_correction():
    start = local_start("CNNW_20150402_020000_CNN_Tonight")
    assert start.isoformat() == "2015-04-01T22:00:00-04:00"
    assert local_start("CNNW_20150102_020000_CNN_Tonight").hour == 21
    printed = date(2015, 4, 2)
    assert supported_day(printed, start, "TRANSCRIPT: 040101CN.V68") == start.date()
    assert supported_day(printed, start, "TRANSCRIPT: 040201CN.V68") is None
    assert supported_day(date(2014, 4, 1), start, "TRANSCRIPT: 040101CN.V68") is None


def test_caption_controls_and_weak_matches():
    text = " ".join(map(str, range(1000)))
    grams = phrases(text)
    assert compare(text, {"a": grams, "b": grams})[-1] == ""
    assert compare(text, {"a": grams, "b": set()})[-1] == ""
    assert compare(text, {"a": grams, "b": phrases("a b c d e")})[-1] == "a"
    assert compare(text, {"a": set(list(grams)[:120]), "b": grams})[-1] == "b"
    assert (
        compare(text, {"a": set(list(grams)[:120]), "b": set(list(grams)[:5])})[-1]
        == ""
    )


def test_left_join_keeps_missing_days_and_never_counts_captions(tmp_path):
    with gzip.open(tmp_path / "videos.gz", "wt") as f:
        f.write("channel,name\nCNN,CNNW_20150102_030000_CNN_Tonight\n")
    (tmp_path / "pages-2015.csv").write_text(
        "date,code,words,notice,url\n"
        "2015-01-01,cnnt,7,1,a\n2015-01-02,ctn,200,0,b\n"
        "2015-01-02,cnnt,200,0,b\n2015-01-02,cnnt,350,0,c\n"
    )
    (tmp_path / "drive-review.jsonl").write_text("")
    build(tmp_path, tmp_path / "videos.gz")
    with (tmp_path / "coverage-2015.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 783
    first, second = [x for x in rows if x["code"] == "cnnt"][:2]
    assert first["recording_starts"]
    assert first["release_pages"] == "0"
    assert first["index_lists_show"] == ""
    assert second["release_pages"] == "2"
    assert (tmp_path / "supplement.jsonl").read_text() == ""


def test_corroborated_gap_is_staged_once_with_original_document(tmp_path):
    body = " ".join(map(str, range(500)))
    document = (
        "1 of 1 DOCUMENTS\nApril 2, 2015\nSHOW: CNN Tonight 10:00 PM EST\n"
        f"{body}\nTRANSCRIPT: 040101CN.V68"
    )
    item = {"file": "source.txt", "number": 1, "document": document}
    (tmp_path / "drive-review.jsonl").write_text(json.dumps(item))
    (tmp_path / "pages-2015.csv").write_text("date,code,words,notice,url\n")
    recordings = tmp_path / "recordings"
    recordings.mkdir()
    for stamp, text in [("20150402", body), ("20150403", "this is a different show")]:
        (recordings / f"CNNW_{stamp}_020000_CNN_Tonight.html").write_text(
            f'<div class="snipin nosel">{text}</div>'
        )
    videos = tmp_path / "videos.gz"
    with gzip.open(videos, "wt") as f:
        f.write("channel,name\n")
    build(tmp_path, videos)
    output = tmp_path / "supplement.jsonl"
    added = json.loads(output.read_text())
    assert added["document"] == document
    assert added["date"] == "2015-04-01"
    assert added["printed_date"] == "2015-04-02"
    (tmp_path / "pages-2015.csv").write_text(
        "date,code,words,notice,url\n2015-04-01,cnnt,8000,0,page\n"
    )
    build(tmp_path, videos)
    assert output.read_text() == ""
