# CNN Transcripts, 2000–2025

[![CNN data on Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.25668135.svg)](https://doi.org/10.5281/zenodo.25668135)
[![License: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

[Version 8 on Zenodo](https://doi.org/10.5281/zenodo.25668135) contains **327,612 CNN website pages and 2,320 additional texts**. The website pages span January 1, 2000 through March 15, 2025 by URL date. A page can cover part of a show, an hour or a longer broadcast. [CNN’s website](https://transcripts.cnn.com/) includes international programming and does not consistently identify the feed.

## Get the data

Sign in to [Zenodo](https://zenodo.org/records/25668135), select **Request access** and describe your research project. Access is restricted to research use. Start with `CNN-README.md` for field definitions and examples.

| Research question | Where to start |
|---|---|
| What did CNN publish? | `cnn-transcripts.parquet` contains one row per website URL. It preserves the original headings and dates alongside proposed corrections and repeat judgments. |
| What else survives? | `cnn-recoveries.parquet` contains archived CNN pages, Internet Archive and UCLA LACC captions, and licensed documents including NewsBank. Different sources can cover the same dialogue. |
| Which dates have text? | `cnn-dates.csv` includes every scheduled program-date, including gaps. `cnn-shows.csv` summarizes them by program. |
| How can I reproduce V8? | `cnn-reproduction.zip` includes scripts, schedules and the evidence used to build V8 from the [V7 page and date files](https://doi.org/10.5281/zenodo.25556385). `SHA256SUMS.txt` checks the downloads. |

## What changed in V8

V8 keeps every V7 URL. It [repairs 404 page bodies](https://github.com/notnews/tv_news/blob/main/coverage/cnn_v7.md), removing duplicated halves on 403 pages and restoring a Larry King transcript that contained only an editor’s note. For example, the [November 25, 2003 page](https://transcripts.cnn.com/show/lkl/date/2003-11-25/segment/00) went from nine words to 8,559.

For [program names](https://github.com/notnews/tv_news/blob/main/coverage/cnn_labels.md), use `program_supported` where available and otherwise keep `program`. The [repeat review](https://github.com/notnews/tv_news/blob/main/coverage/cnn_repeats.md) and [recording comparisons](https://github.com/notnews/tv_news/blob/main/coverage/cnn_unmarked.md) distinguish copied text from evidence that a program aired twice.

For event studies, check [the date decisions](https://github.com/notnews/tv_news/blob/main/coverage/cnn_dating.md). At 17 URLs, the Wayback Machine preserved earlier transcripts that CNN later replaced with other stories. Join `dating_version` in the page table to `ref` in the recovery table to read the earlier text. Both versions survive.

## Coverage

Across **16 selected programs through 2024**, V8 has some text for **37,641 of 39,391 scheduled program-dates** (about 96%). A program-date is one show on one scheduled day. A single segment counts, and holidays and preemptions stay in the schedule. This measure cannot establish whether a full episode survives.

| Evidence on the same schedule | Dates added | Dates with text |
|---|---:|---:|
| [V7 website pages](https://github.com/notnews/tv_news/blob/main/coverage/cnn_v7.md) | — | 37,485 |
| Existing pages filed under other codes | 42 | 37,527 |
| [Newly recovered texts](https://github.com/notnews/tv_news/blob/main/coverage/cnn_wayback.md) | 114 | 37,641 |

Only 193 of the 2,320 recoveries fill uncovered dates. For instance, [two Larry King editions](https://github.com/notnews/tv_news/blob/main/coverage/cnn_handoffs.md) on January 20, 2004 count once. The remaining texts cover dates already represented, other versions, a repeat or [programming outside the schedule](https://github.com/notnews/tv_news/blob/main/coverage/cnn_outside.md).

To calculate coverage for a period, filter `cnn-dates.csv` by `show` and `date`, then average `with_text`. For *Anderson Cooper 360*, coverage rose from 5,235 to 5,263 of 5,562 scheduled dates. The [program-year counts](https://github.com/notnews/tv_news/blob/main/coverage/cnn_wayback_years.csv) are public.

Eight documented preemptions and 1,742 unresolved dates account for the rest. A [stricter count](https://github.com/notnews/tv_news/blob/main/coverage/cnn_unmarked.md#what-this-changes-for-coverage) sets aside nine more dates with evidence of replacement programming and retains four dates supported by captions. That leaves 37,632 of 39,391.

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

The table below describes the scraper’s `to-parquet` command. For the published V8 schema and additional fields, see `CNN-README.md` in the download.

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

These commands collect new pages and convert legacy CSVs. To reproduce V8, use the release archive described above.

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

Gaurav Sood (2026). *CNN Transcripts, 2000–2025, with Program Coverage through 2024* (Version 8.0). Zenodo. [https://doi.org/10.5281/zenodo.25668135](https://doi.org/10.5281/zenodo.25668135)

The [original Harvard Dataverse collection](https://doi.org/10.7910/DVN/ISDPJU) is by Gaurav Sood and Suriyan Laohaprapanon. See [CITATION.cff](CITATION.cff) for both references.

## License

The code is under the MIT license. Data access is restricted to research use. Rights remain with the respective owners.

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [notnews/tv_transcripts_fox](https://github.com/notnews/tv_transcripts_fox) — Fox News transcripts and captions, 2003–2022. Data on Zenodo; request access there.
- [notnews/tv_transcripts_msnbc](https://github.com/notnews/tv_transcripts_msnbc) — MSNBC Transcripts: 2008–2022
- [notnews/tv_transcripts_nbc](https://github.com/notnews/tv_transcripts_nbc) — NBC-hosted MSNBC transcripts 2008–2014
- [notnews/tv_transcripts_coverage](https://github.com/notnews/tv_transcripts_coverage) — Transcript coverage by network, program and year, with methods and evidence for interpreting gaps.
- [notnews/tv_captions_archive](https://github.com/notnews/tv_captions_archive) — Closed captions from Internet Archive TV News, 2009–2023

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->

## Maintenance

This is a point-in-time data collection. See the [shared maintenance policy](https://github.com/soodoku/data-repos#maintenance-policy). Run the affected parser tests when code changes and the relevant data validators when inputs or outputs change. Full-data checks and publication are explicit operations. Routine edits do not require hosted CI, Docker, a Python-version matrix, Preen or pre-commit.
