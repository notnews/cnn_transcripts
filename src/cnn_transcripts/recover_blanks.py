"""Recheck blank CNN pages on CNN hosts while preserving V6."""

import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import defaultdict
from urllib.parse import urlsplit
from zipfile import ZipFile

from requests.exceptions import RequestException

from cnn_transcripts.coverage import page_metadata
from cnn_transcripts.inventory import ROOT
from cnn_transcripts.parsers import ParseError, parse_transcript
from cnn_transcripts.prepare_calendar import identity
from cnn_transcripts.scrape import make_session


def recover(row, session):
    """Keep the original row key and require dated CNN evidence for use."""
    url = row["url_or_id"].replace("http://", "https://", 1)
    result = {
        "source": row["source"],
        "row": int(row["row"]),
        "original_url": row["url_or_id"],
    }
    key = identity(url)
    if not key or not re.fullmatch(
        r"https://www\.cnn\.com/TRANSCRIPTS/\d{4}/\d{1,2}/\w+\.\d+\.html", url
    ):
        return dict(result, status="unknown_url")
    try:
        response = session.get(url)
        response.raise_for_status()
    except RequestException as exc:
        code = exc.response.status_code if exc.response is not None else None
        if code in (403, 429):
            raise
        return dict(result, status="request_error", http_code=code)
    if urlsplit(response.url).hostname not in {
        "www.cnn.com",
        "transcripts.cnn.com",
        "edition.cnn.com",
    }:
        return dict(result, status="redirect")
    result["html_sha256"] = hashlib.sha256(response.content).hexdigest()
    try:
        t = parse_transcript(response.text, response.url)
    except ParseError:
        return dict(result, status="parse_error")
    if not t.text.strip():
        status = "empty"
    elif (
        not t.aired_date or str(t.aired_date) != key[0] or key[0] != row["source_date"]
    ):
        status = "check_date"
    elif (
        not t.program or t.program.strip().casefold() != row["show"].strip().casefold()
    ):
        status = "check_show"
    elif (
        t.wordcount < 100
        and "DID NOT AIR" in (t.text + " " + (t.subhead or "")).upper()
    ):
        status = "notice"
    else:
        status = "candidate"
    return dict(result, status=status, page=t.to_record())


def recheck_segments():
    """Recheck export 5 and unresolved empty show-dates in export 7 once per URL."""
    dest = ROOT / "cnn-segments.jsonl"
    with ZipFile(ROOT / "cnn-audit.zip") as audit:
        seen = {
            identity(json.loads(line)["url"])
            for line in audit.read("recovered.jsonl").splitlines()
        }
    if dest.exists():
        with dest.open() as src:
            seen.update(identity(json.loads(line)["url"]) for line in src)
    with (ROOT / "cnn-dates.csv").open() as f:
        gaps = {
            (r["date"], r["show"])
            for r in csv.DictReader(f)
            if r["status"] == "empty" and r["restored"] == "0"
        }
    targets = defaultdict(list)
    with gzip.open(ROOT / "cnn-rows.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            key = r["url_date"], r["code"], r["segment"]
            if not key[0] or key in seen:
                continue
            if r["status"] != "blank":
                seen.add(key)
            elif r["source"] == "cnn-5.7z" or (
                r["source"] == "cnn-7.csv.gz" and key[:2] in gaps
            ):
                targets[key].append([r["source"], int(r["row"])])
    with make_session(30, 2, 45) as session, dest.open("a") as out:
        for key in sorted(targets, key=lambda k: (k[:2] not in gaps, k[0] < "2006", k)):
            if key in seen:
                continue
            day, code, segment = key
            url = (
                f"https://transcripts.cnn.com/show/{code}/date/{day}/segment/{segment}"
            )
            result = {"url": url, "positions": targets[key]}
            try:
                response = session.get(url)
                response.raise_for_status()
            except RequestException as exc:
                status = exc.response.status_code if exc.response is not None else None
                if status in (403, 429):
                    raise
                result.update(status="request_error", http_code=status)
            else:
                result["html_sha256"] = hashlib.sha256(response.content).hexdigest()
                result.update(screen(response, key))
            out.write(json.dumps(result) + "\n")
            out.flush()


def screen(response, key):
    """Missing CSV headers make the caption check necessary even after a date match."""
    if (
        urlsplit(response.url).hostname != "transcripts.cnn.com"
        or identity(response.url) != key
    ):
        return {"status": "redirect"}
    try:
        page = parse_transcript(response.text, response.url).to_record()
    except ParseError:
        return {"status": "parse_error"}
    words, notice = page_metadata(page)
    if notice:
        status = "notice"
    elif not words:
        status = "empty"
    elif page["aired_date"] != key[0]:
        status = "check_date"
    elif not page["program"]:
        status = "check_show"
    else:
        status = "candidate"
    return {"status": status, "page": page}


def main():
    """Append each result once and allow interrupted requests to resume."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--segments", action="store_true")
    if parser.parse_args().segments:
        recheck_segments()
        return
    dest = ROOT / "cnn-1-rechecks.jsonl"
    seen = set()
    if dest.exists():
        with dest.open() as f:
            seen = {json.loads(line)["row"] for line in f}
    with (
        make_session(24, 2, 45) as session,
        gzip.open(ROOT / "cnn-index.csv.gz", "rt", newline="") as src,
        dest.open("a") as out,
    ):
        for row in csv.DictReader(src):
            if (
                row["source"] != "cnn-1.7z"
                or row["text_sha256"]
                or int(row["row"]) in seen
            ):
                continue
            result = recover(row, session)
            out.write(json.dumps(result) + "\n")
            out.flush()


if __name__ == "__main__":
    main()
