# CNN Transcripts, 2000–2025

[![CNN data on Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.25556385.svg)](https://doi.org/10.5281/zenodo.25556385)
[![License: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

The [V7 release on Zenodo](https://doi.org/10.5281/zenodo.25556385) contains **327,612 CNN transcript pages** dated January 1, 2000 through March 15, 2025. A page can cover a single segment, an hour or a longer broadcast. [CNN’s website](https://transcripts.cnn.com/) includes international programming and does not consistently identify the feed.

## Get the data

Sign in to [Zenodo](https://zenodo.org/records/25556385), select **Request access** and describe your research project. Access is restricted to research use.

| If you want to… | Start with |
|---|---|
| Analyze transcript text | `cnn-transcripts.parquet` and the field guide in `CNN-README.md`. Each row represents one website page with text. |
| Measure coverage | `cnn-shows.csv` for totals by program and `cnn-dates.csv` for individual dates, including those with no text. |
| Rebuild V7 | `cnn-reproduction.zip` for code, schedules, tests and saved CNN responses. Get the original inputs from [V6](https://doi.org/10.5281/zenodo.25476484) and follow `CNN-README.md`. |

V7 includes 12 pages recovered for V6 and 957 more recovered from CNN. It preserves the original row references and flags identical text across different URLs. Use the table directly without appending the saved responses.

## Coverage

Across **16 selected programs through 2024**, V7 has text for **37,485 of 39,391 scheduled program-dates** (about 95%). A program-date is one show on one scheduled day. Even a single segment counts, and the schedule includes holidays and preemptions. This measure cannot establish whether a full episode survives.

For example, V7 has 7,934 pages for *Anderson Cooper 360* on 5,235 of 5,562 scheduled dates. To calculate coverage for a period, filter `cnn-dates.csv` by show and date, then average `with_text`. Use `n_transcripts` to count pages.

| Evidence | Dates with text | What it includes |
|---|---:|---|
| [Published V7](https://github.com/notnews/tv_news/blob/main/coverage/cnn_v7.md) | 37,485 | CNN website pages in the Zenodo download |
| [Subsequent research](https://github.com/notnews/tv_news/blob/main/coverage/cnn_wayback.md) | 37,641 | V7 plus later recoveries, including archived pages and additional sources |

Both counts use the same 39,391 scheduled dates. The later recoveries are separate from V7. The [date review](https://github.com/notnews/tv_news/blob/main/coverage/cnn_dating.md) also found 17 earlier transcripts at URLs now carrying different stories. The recoveries leave the calendar counts unchanged. See the [page-level decisions](https://github.com/notnews/tv_news/blob/main/coverage/cnn_dating_decisions.csv) before using URL dates to study individual events.

## Original source files

The eight archives from [Harvard Dataverse V5](https://doi.org/10.7910/DVN/ISDPJU), preserved in [Zenodo V6](https://doi.org/10.5281/zenodo.25476484), contain **336,902 source rows**. This count includes repeated URLs, non-airing notices and blank records. The [V6 coverage audit](https://github.com/notnews/tv_news/blob/main/coverage/cnn.md) covers three evening programs from 2010 through 2024.

### V6 audit details

V6 preserves the eight archives and readme from [Harvard V5](https://doi.org/10.7910/DVN/ISDPJU). Download `cnn-audit.zip` for the source index and recovered pages, and `CNN-coverage-2010-2024-revision-2.zip` for the evening program calendars. The source index identifies 1,981 blank text fields and 10,964 exact repeats of earlier nonempty fields. Repeated notices can appear on unrelated dates.

The [coverage audit](coverage-audit.md) distinguishes missing pages from non-airing notices. Twelve recovered CNN pages supply ten empty source rows and two previously absent URLs. For example, row 61,226 of `cnn-7.csv.gz` corresponds to [OutFront on March 14, 2019](https://transcripts.cnn.com/show/ebo/date/2019-03-14/segment/01).

The [coverage audit](coverage-audit.md) compares scheduled shows, CNN index links and independent recordings. For three evening programs in 2010–2024, the Harvard release has text for **9,070 of 9,473 weekday show-dates (95.75%)** after excluding 372 dates with only non-airing notices. Keeping every weekday gives 9,070 of 9,845 (92.13%). Additional research copies remain separate from the published files.

### Source inventory

| File | Aired | Source rows |
|---|---|---|
| `cnn-1.csv` | 2000-01-01 to 2000-04-20 | 7,017 |
| `cnn-2.csv` | 2000-04-21 to 2001-04-03 | 21,381 |
| `cnn-3.csv` | 2001-04-04 to 2002-08-06 | 35,269 |
| `cnn-4.csv` | 2002-08-07 to 2002-09-16 | 2,343 |
| `cnn-5.csv` | 2002-09-17 to 2012-05-18 | 101,336 |
| `cnn-6.csv` | 2012-05-19 to 2014-06-17 | 23,536 |
| `cnn-7.csv` | 2014-06-18 to 2022-02-05 | 102,458 |
| `cnn-8.csv` | 2022-02-01 to 2025-03-15 | 43,562 |

`cnn-7` and `cnn-8` overlap by five days. The V6 audit recovered two July 2024 segments missed by the original scraper.

### Legacy CSV conversion

The table below describes the scraper’s `to-parquet` command. For the published V7 schema and additional fields, see `CNN-README.md` in the download.

| CSV | Parquet | Notes |
|---|---|---|
| `url` | `url` | As fetched. Old form `.../TRANSCRIPTS/0507/12/lkl.01.html`, new form `.../show/acd/date/2025-03-14/segment/01`. |
| `program.name` | `program` | Show name as printed, e.g. `CNN LARRY KING LIVE`. |
| `subhead` | `subhead` | Segment title. From 2024 CNN appends the slot ("Aired 8-9p ET"); the scraper strips it. |
| `year`, `month`, `date` | `aired_date` | `date32`. |
| `time` | `aired_time` | `HH:MM`, 24-hour, as printed. |
| `timezone` | `timezone` | Almost always `ET`. |
| `uid` | `uid` | `<show code>.<segment>`, e.g. `lkl.01`, `acd.01`. |
| `path` | `path` | URL path after the host, e.g. `0507/12/lkl.01.html`. The CSVs kept only the last two segments. |
| `wordcount` | `wordcount` | `int32`, recomputed from `text` where the CSV left it blank. |
| `text` | `text` | Paragraphs joined by newlines. The "THIS IS A RUSH TRANSCRIPT" and "TO ORDER A VIDEO" notices are removed. |
| `channel.name` | dropped | Constant. |
| `duration` | dropped | Never populated. |
| | `source` | Input file the row came from. |

### Before 2000

CNN’s [October 1, 1999 index](http://edition.cnn.com/TRANSCRIPTS/1999.10.01.html) predates this collection. The original search found no usable transcripts through that index. The Internet Archive’s index contained just two distinct CNN transcript URLs captured before 2000 and eight daily indexes from 1999, mostly redirects. Archive Team’s [CNN Transcript Collection 2000–2012](https://archive.org/details/cnn-transcripts-2000-2012) overlaps the years covered here.

## How the data were collected

The scraper visits the daily index `https://transcripts.cnn.com/TRANSCRIPTS/YYYY.MM.DD.html`, follows every transcript link, and parses the page. The parser identifies the page layout before extracting text.

| Aired | Index page | Transcript page |
|---|---|---|
| 2000-01-01 to 2001-04-03 | `<LI><A HREF>` list | `<h2>` program, `<h3>` subhead, bare "Aired ..." text, `<p>` paragraphs |
| 2001-04-04 to 2002-09-16 | `<LI><A HREF>` list | `<h2>` program, `<h4>` subhead, body in a following `<table>` split by `<br>` |
| 2002-09-17 onward | `div.cnnTransDate` + `div.cnnSectBulletItems` | `p.cnnTransStoryHead`, `p.cnnTransSubHead`, `p.cnnBodyText` (first is the "Aired" line) |

From 2024 the links changed to `/show/<code>/date/<YYYY-MM-DD>/segment/<NN>`. The page markup stayed the same. Each layout has a fixture in `tests/fixtures/` taken from the Wayback Machine (see `tests/fixtures/SOURCES.md`) and a test asserting the parsed fields.

The scripts that produced the eight CSVs are preserved at commit [`26aa2e1`](https://github.com/notnews/cnn_transcripts/tree/26aa2e1c1cfa5f96a75f1f567a2b15394c0e671c/scripts). They were rewritten in 2026 into the package here, fixing three parsing errors. The original scripts missed single-digit hours, sometimes carried over a previous page’s date and kept only the last paragraph in some layouts.

## Scraper usage

These commands collect new pages and convert legacy CSVs. To reproduce V7, use the release archive described above.

```bash
uv sync --group dev

# Scrape a date range into an append-only JSONL checkpoint. Re-running the same
# command skips URLs already in the file, so you can resume after an interruption.
uv run cnn-transcripts scrape --start 2025-03-16 --end 2025-03-31 --out data/cnn.jsonl

# Combine legacy CSVs and JSONL into one typed Parquet file, deduplicated by URL.
uv run cnn-transcripts to-parquet data/cnn-*.csv data/cnn.jsonl --out data/cnn_transcripts.parquet

# Add a file to the Dataverse dataset (needs DATAVERSE_API_TOKEN in the environment).
uv run cnn-transcripts upload data/cnn_transcripts.parquet
```

`scrape` defaults to 60 requests per minute, three retries, and a 30-second timeout. It exits non-zero and lists the failed URLs if any transcript could not be fetched.

Run the development checks with `uv run ruff check . && uv run ruff format --check . && uv run pytest`.

## Citation

Gaurav Sood (2026). *CNN Transcripts, 2000–2025, with Program Coverage through 2024* (Version 7.0). Zenodo. [https://doi.org/10.5281/zenodo.25556385](https://doi.org/10.5281/zenodo.25556385)

For the original Harvard Dataverse collection, see [CITATION.cff](CITATION.cff).

## License

Code is MIT. CNN owns the transcripts. Access is restricted to research use.

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [notnews/fox_news_transcripts](https://github.com/notnews/fox_news_transcripts) — Fox News Transcripts 2003--2025
- [notnews/msnbc_transcripts](https://github.com/notnews/msnbc_transcripts) — MSNBC Transcripts: 2008–2022
- [notnews/nbc_transcripts](https://github.com/notnews/nbc_transcripts) — NBC-hosted MSNBC transcripts 2008–2014
- [notnews/archive_news_cc](https://github.com/notnews/archive_news_cc) — Closed captions from Internet Archive TV News, 2009–2023
- [notnews/top_news](https://github.com/notnews/top_news) — Collecting news URLs hourly from major national news sites since 2022

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->

## Maintenance

This is a point-in-time data collection. See the [shared maintenance policy](https://github.com/soodoku/data-repos#maintenance-policy). Run the affected parser tests when code changes and the relevant data validators when inputs or outputs change. Full-data checks and publication are explicit operations. Routine edits do not require hosted CI, Docker, a Python-version matrix, Preen or pre-commit.
