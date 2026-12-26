"""Check that missing pages, notices and recordings cannot create dialogue."""

import hashlib

import pytest

from cnn_transcripts.inventory import gap_reason, inspect_row


def test_notice_and_bad_date_survive_source_join():
    url = "https://transcripts.cnn.com/TRANSCRIPTS/0702/12/cnr.04.html"
    row = {
        "url": url,
        "year": "3007",
        "month": "2",
        "date": "12",
        "text": "Did Not Air. END",
    }
    row["subhead"] = ""
    index = {
        "source": "cnn-5.7z",
        "row": "5",
        "url_or_id": url,
        "source_date": "3007-02-12",
        "text_sha256": hashlib.sha256(row["text"].encode()).hexdigest(),
        "same_text_as": "",
    }
    result = inspect_row("cnn-5.7z", 5, row, index)
    assert result["date_check"] == "different"
    assert result["source_date"] == "3007-02-12"
    assert result["url_date"] == "2007-02-12"
    assert result["status"] == "notice"
    with pytest.raises(ValueError, match="Index mismatch"):
        inspect_row("cnn-5.7z", 5, dict(row, text="replacement"), index)


def test_recording_and_reference_are_not_transcripts():
    row = {"status": "notice", "slot": "same_show", "restored": "0", "supplement": "1"}
    assert gap_reason(row) == "recording_lead"
    assert gap_reason(dict(row, slot="other_label")) == "notice_only"
    assert gap_reason(dict(row, status="empty", restored="1")) == "restored"
    assert gap_reason(dict(row, status="represented")) == "original"
