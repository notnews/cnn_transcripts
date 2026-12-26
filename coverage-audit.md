# CNN coverage pilot

This historical audit describes the original exports and work through V7. See the [current coverage comparison](https://github.com/notnews/tv_news/blob/main/coverage/cnn_wayback.md) for subsequent additions.

## Results for 2010–2024

The Harvard release has text for **9,070 of 9,473 weekday show-dates (95.75%)** after excluding 372 dates with only non-airing notices. Keeping every weekday gives 9,070 of 9,845 (92.13%). The remaining 403 gaps include 400 dates without a page and three with only empty pages. The calendar treats CNN Tonight and Don Lemon Tonight as one series.

| Series | All weekdays | Notice only | Adjusted dates | With text | Adjusted coverage |
|---|---:|---:|---:|---:|---:|
| Anderson Cooper 360 | 3,913 | 150 | 3,763 | 3,656 | 97.16% |
| Erin Burnett OutFront | 3,457 | 73 | 3,384 | 3,296 | 97.40% |
| CNN Tonight and Don Lemon Tonight | 2,475 | 149 | 2,326 | 2,118 | 91.06% |

A notice can refer to just one hour. On [April 26, 2019](https://transcripts.cnn.com/show/cnnt/date/2019-04-26/segment/01) CNN says the 11 p.m. hour did not air. The [10 p.m. recording](https://archive.org/details/CNNW_20190427_020000_CNN_Tonight_With_Don_Lemon) opens with Don Lemon introducing CNN Tonight. Conversely, the [March 19, 2020 recording](https://archive.org/details/CNNW_20200320_000000_Anderson_Cooper_360) labeled Anderson Cooper 360 opens with a coronavirus town hall.

Of the 372 notice-only dates, 20 have a same-show recording start in the scheduled hour. Keeping all 20 in the denominator yields **9,070 / 9,493 (95.54%)**. Another 127 have matching starts only before 6 a.m. Eastern, seven have other off-hour starts, 201 have recordings with no matching label and 17 lack recording starts altogether. An overnight start alone cannot establish a repeat. The 191 dates with both text and a notice count as represented throughout. None of these estimates measures complete episodes or the fraction of all actual broadcasts transcribed.

The [schedule rules](src/cnn_transcripts/periods.csv) use weekday continuity as a proxy. CNN documented [the 2011 Anderson Cooper move](https://cnnpressroom.blogs.cnn.com/2011/08/08/ac360-on-the-frontlines-of-famine-airs-at-8pm-et-and-10pm-et/), [OutFront's premiere](https://cnnpressroom.blogs.cnn.com/2011/09/28/11547/) and [the 2022 midterm lineup](https://cnnpressroom.blogs.cnn.com/2022/09/22/cnn-announces-new-programming-lineup-through-midterm-elections/). The exact 2014 switch week and the end of the 2023 run are approximate. The recording index ends August 20, 2024. Among 8,738 opportunities with a matching recording start in the expected slot, 8,663 have text (99.14%). That subset favors dates with good recording coverage.

### What changed

Ten 2015 documents and [OutFront on March 14, 2019](https://transcripts.cnn.com/show/ebo/date/2019-03-14/segment/01) add eleven dates (9,081 of 9,473 adjusted, 95.86%, or 92.24% of all weekdays). The latter page had an empty body in the release. CNN currently prints a time of 19:0 and supplies 8,587 words. [Anderson Cooper on August 18, 2017](https://transcripts.cnn.com/show/acd/date/2017-08-18/segment/01) still has an empty body even though the page lists topics.

The local recovered.jsonl has twelve CNN records. Ten replace empty bodies, of which nine belong to dates already covered. Five 2010 second segments share 84–94% of their distinct five-word phrases with the first segment. The other two records are [CNN News Central on July 24, 2024](https://transcripts.cnn.com/show/cnc/date/2024-07-24/segment/08) and [The Source on July 25, 2024](https://transcripts.cnn.com/show/skc/date/2024-07-25/segment/01), outside the calendar. [July 27's missing Newsroom link](https://transcripts.cnn.com/show/cnr/date/2024-07-27/segment/04) only reports that it did not air. For a repaired corpus, replace empty rows by date, raw code and segment before deduplicating. Appending the recoveries after the old rows would discard replacements in the original first-URL-wins converter.

### Reproduction

The companion's calendar_coverage.py regenerates coverage.csv, gaps.csv, exceptions.csv and summary.csv offline from the included metadata. The local research build also uses saved CNN HTML, the screened Drive documents and the Stanford recording inventory from the Fox checkout. After rebuilding the 2015 pilot, use the command below.

```sh
uv run python -m cnn_transcripts.prepare_calendar --videos ../fox_news_transcripts/data/audit/videos.csv.gz
```

Supply --sources followed by the four gzip-compressed CSV paths in run order (5 through 8) to refresh the local page metadata. The local build keeps the recovered text out of the release directory. The separate overlap.csv is a fixed check against same-day release pages. Its share is the maximum number of distinct five-token sequences shared with any single page divided by the number in the recovery.

## What counts as covered?

Start with two separate lists. Each answers a different question.

1. **Scheduled shows.** What share of regular show-dates has any transcript text? Build one row per show and Eastern date from dated schedule evidence before looking at the transcripts. Keep the show, network, start and end dates, weekdays, hours, source and whether the rule is inferred. Separate CNN US, CNN International and HLN. Keep the original schedule when a special replaces a show. Record the evidence for the replacement separately. For programs spanning multiple hours, also measure coverage by slot. One page can represent a date while missing most of the program.
2. **Published pages.** What share of links listed by CNN did we retrieve and parse? Keep a calendar of index dates, including failed and unavailable indexes. On readable days retain each listed link, its original URL and a normalized show/date/segment key. Distinguish missing downloads, empty bodies, date conflicts and repeated links. Report coverage conditional on readable indexes, with unknown days alongside it. Preserve pages outside the regular schedule.

Keep recordings and captions in separate tables with source, raw label, timestamp, time zone, text availability and content checks. Use them to investigate discrepancies. A label can describe the planned show even when something else aired. For a recording check from 2010 onward, [Stanford](https://tvnews.stanford.edu/data) uses Internet Archive recordings. Count those two as one source. Compare text against both the intended show and competing programming in the same slot before assigning a match. Keep how much of a show survives separate from whether any page survives.

## Reliable Sources, 2011

[CNN's January 23 schedule](https://cnnpressroom.blogs.cnn.com/2011/01/23/transcript-reliable-sources-for-sunday-january-23/) says Sundays at 11 a.m. ET. Applying that rule for the year gives 52 Sundays. This assumes schedule continuity. Match nonempty Dataverse pages by URL code rs and URL date, regardless of start time. There are 49 represented Sundays (94.2%). Only 46 start at exactly 11. May 22 starts at 11:30, June 12 and July 3 at 10. An exact time requirement would lose three matches.

| Sunday without an rs page | CNN at 11 a.m. ET | LACC label for Reliable Sources | Interpretation |
|---|---|---|---|
| Aug 28 | cnr.05, storm Irene | absent | probable preemption |
| Sep 11 | se.06, 9/11 memorial | absent | probable preemption |
| Oct 16 | sotu.02, MLK memorial dedication | 20,418 cleaned characters | confirmed preemption |

On October 16 Candy Crowley explicitly says “RELIABLE SOURCES” will return next week. The LACC record (131855 counting the header) says “special edion state union” and “reliabl sourc willeturn next week.” The caption label would create a false missing-transcript finding. The other two substitutions establish what occupied the slot, leaving open whether the show moved. Among the 52 Sundays, LACC has 38 nonempty rows with the show label, 12 empty and two absent. No caption contributes to the 49.

The local data/coverage-pilot/transcripts.csv contains one row per Sunday. The evidence fields identify the rs page or, if absent, the other page at 11. cleaned_with_text counts the related CNN ZIP separately. In captions.csv, rows counts LACC labels and nonempty requires text. Both are local audit outputs excluded from Git.

## Source comparison

The [Dataverse](https://doi.org/10.7910/DVN/ISDPJU) files cnn-1 through cnn-6 have 190,882 CSV rows, 188,936 distinct literal URLs and 1,087 rows with blank or whitespace-only bodies. Those counts precede conversion. An identical URL alone does not prove identical text. For example, cnn-3 repeats the path 0104/07/.00.html seven times. Check the original index before interpreting those rows as seven segments. The last two releases were outside this comparison.

The Desktop CNN file contains 181,317 processed rows, 327 empty texts and a Newsroom date of 3007-02-12. Dataverse cnn-5 data row 59589 shares that date, although the URL contains 0702/12/cnr.04.html. All plausible CNN ZIP dates (2000-01-01 through 2014-03-07) appear somewhere in the first six CSV date fields. This tests dates only.

For a stricter check, restrict both sources to September 28, 2006 through February 29, 2012 inclusive. These are the endpoints of the CNN caption sample. Count distinct dates with text for each literal label or URL code. Every listed pair has identical date sets across the CNN ZIP and Dataverse. This does not test segment identity or completeness.

| CNN ZIP label | Dataverse code | Common dates | Dates unique to either |
|---|---|---:|---:|
| RELIABLESOURCES | rs | 261 | 0 |
| ANDERSONCOOPER | acd | 1,425 | 0 |
| LARRYKING | lkl | 1,389 | 0 |
| NEWSROOM | cnr | 1,970 | 0 |
| THESITUATIONROOM | sitroom | 1,553 | 0 |
| AMERICANMORNING | ltm | 1,369 | 0 |

LACC has 24,109 CNN rows across 25 labels, including 1,416 empty texts and one undated nonempty record. The remaining 22,692 rows represent 11,290 labeled show-dates. The two NewsBank Desktop files have only Fox (17,296) and MSNBC (16,287). The [project paper](https://www.danweitzel.net/files/drafts/not_news.pdf#page=6) describes UCLA captions and scraped CNN pages separately.

The 2014–15 Drive exports also provide an independent way to locate candidate pages. The first CNN Tonight document reports January 5, 2015, 10 p.m. EST and 7,250 words. Its header reports 261 documents. The next section compares the documents directly. Both sources can reproduce errors made by CNN.

## Drive transcript comparison, 2014–15

Keep the six restricted show folders. The 13 exports contain 2,828 numbered documents. Anderson Cooper numbering skips 61 and 307 in 2014 and 56, 93, 141, 145, 148 and 220 in 2015. The numbers alone cannot tell us why. No captions entered this comparison.

I used the local covered copy of cnn-6 through June 17, 2014 and Harvard's cnn-7 thereafter. The latter's MD5 matched Harvard's published b40acfded5e974311b28195eff2068e4. For each Drive document I lowercased text, extracted runs of ASCII letters and digits and took seven consecutive tokens starting at each sixteenth of the document, excluding the endpoints. I searched every page with the same URL date regardless of show or hour. The 15 probes sample the whole export record, including metadata. This is a screen for overlap. It cannot establish identical text, a correct air date, or rights to redistribute it.

| Finding | Documents |
|---|---:|
| One page matched at least 12 probes | 2,789 |
| Multiple pages met that threshold | 14 |
| Explicit did-not-air notices | 5 |
| All 15 probes hit the previous date (August 19, 2014, CNN Tonight) | 1 |
| All 15 hit a live CNN page with a suspect year | 1 |
| Remaining candidates for review | 18 |

The best same-day scores were either 0–2 or 12–15. Searching all 2014–15 dates for the 20 longer exceptions turned up just the previous-day match at three or more probes. Among the 18 remaining candidates, ten have no other strong match for the same show-date. They are CNN Tonight (Aug 4, 11, 17, Sep 29, Oct 9), OutFront (Mar 13, Aug 31, Sep 3) and Anderson Cooper (Aug 19, Sep 29), all 2015. Check these against a recording or other dated evidence first. The other eight have another document matching on the same show-date. For example, CNN Tonight records 65 and 66 both claim April 2, 2015 at 10 p.m. Only 65 matches. Counting records as scheduled airings would double that slot.

### What the daily indexes add

On the 23 distinct dates selected by the 25 weak matches, CNN lists 901 distinct date/code/segment keys. The release contains 898 of them. All 18 release-only keys are sn. This sample deliberately concentrates on discrepancies and cannot estimate site-wide completeness. The January 5, 2015 control separately had 39 of 39 links plus sn. Its 10 p.m. CNN Tonight page matched all 15 probes despite 7,250 reported words versus 7,960 space-separated page tokens.

I saved the three additional pages locally. [January 28](https://transcripts.cnn.com/show/nwsm/date/2014-01-28/segment/01) and [February 27](https://transcripts.cnn.com/show/nwsm/date/2014-02-27/segment/01) are News Stream, outside the six Drive shows. [April 28](https://transcripts.cnn.com/show/cnnt/date/2014-04-28/segment/01) and Drive both say 2014. The story describes Baltimore's curfew, documented in the [city's 2015 timeline](https://mayor.baltimorecity.gov/sites/default/files/Timeline%20Highlights%20%28Final%29_0.pdf#page=26). Preserve both source dates and flag the likely wrong year.

### Cleanup decision

The local data/coverage-pilot directory holds drive-files.csv (22 files, 22 distinct Drive SHA-256 values), drive-comparison.csv (one row per document), indexes.csv (one row per key across both sources) and cnn/ (index and page captures). Low-scoring URLs are search leads only. No Drive file was deleted. The nine normalized archives include transformed inputs. None has a verified equivalent deposited elsewhere in this audit. The 13 text exports preserve independent document numbers, metadata and exceptions. For future cleanup require a downloadable repository version with matching file or unpacked content and preserved metadata, then check references to the Drive file before retiring it.

## The 2015 weekday calendar and transcript supplement

I used Monday through Friday as a schedule proxy, including holidays. [CNN's lineup](https://cnnpressroom.blogs.cnn.com/2014/04/10/cnn-announces-new-primetime-schedule/amp/) and [2015 year-end review](https://cnnpressroom.blogs.cnn.com/2015/12/30/cnn-ends-2015-as-fastest-growing-net-tops-msnbc-1-on-weekends-full-release/) support the usual hours. A [TV listing](https://www.broadwayworld.com/bwwtv/tvshows/CNN-Tonight-with-Don-Lemon) places CNN Tonight at 9 p.m. on Fridays. Schedule continuity is an assumption. The denominator measures regular opportunities, including possible replacements. It cannot establish how many episodes actually aired.

| Program and usual Eastern start | Weekdays | Release dates | Added dates | Combined |
|---|---:|---:|---:|---:|
| Erin Burnett OutFront, 7 p.m. | 261 | 248 | 2 | 250 |
| Anderson Cooper 360, 8 p.m. | 261 | 246 | 2 | 248 |
| CNN Tonight, 10 p.m. or 9 on Friday | 261 | 206 | 6 | 212 |
| All three | 783 | 700 | 10 | 710 |

Coverage rises from 89.4% to 90.7%. Count each show once per date with a nonempty page, excluding short did-not-air notices. Use the URL date and codes ebo, acd and cnnt, including ctn for CNN Tonight. Time is supporting evidence. Dropping Fridays for CNN Tonight changes its release coverage from 206/261 (78.9%) to 185/209 (88.5%), and its combined coverage to 190/209 (90.9%). None of the 83 gaps across 60 weekdays had a corresponding show code on the saved CNN daily index. A current index can differ from the original publication.

### Which documents qualify?

Compare each of the 20 long exceptions with every nonempty saved recording in the review set. Count distinct five-word sequences after lowercasing and splitting into ASCII letters and digits, as in the Fox project. Require at least 100 shared phrases and 20% of the document's phrases in one recording, with every other recording below that bar. Recording dates and times come from converting UTC identifiers to America/New_York. This tests overlap within a limited set of alternatives. It does not demonstrate complete transcription.

Only Drive documents can fill gaps. The original export stays intact. Captions supply evidence only. The following dates had no same-show release page. As a separate check, the union of all released pages on each of those dates matched just 1.9% to 11.6% of the respective documents' distinct phrases.

- OutFront adds March 13 and August 31. The [September 3 recording](https://archive.org/details/CNNW_20150903_230000_Erin_Burnett_OutFront) reports zero duration. Its Drive document stays unresolved.
- Anderson Cooper adds August 19 and September 29.
- CNN Tonight adds August 4, 11 and 17, September 29 and October 9, plus April 1. Document 66 says April 2. Its internal ID 040101CN.V68 indicates April 1, and [the April 1 recording](https://archive.org/details/CNNW_20150402_020000_CNN_Tonight) matches 1,931 of 8,970 phrases versus 47 for the runner-up. The ten additions fall to nine if printed dates must agree. The April match also fails a stricter 25% cutoff.

The Baltimore curfew document matches 7,250 of 10,547 phrases in the [2015 recording](https://archive.org/details/CNNW_20150429_020000_CNN_Tonight), far above the runner-up's 45. The supplement excludes this year conflict. The two recovered 2014 News Stream pages are outside this calendar and saved separately.

### Rebuild locally

With the local research inputs in data/coverage-pilot, run the following from the project root.

```sh
uv run python -m cnn_transcripts.coverage --videos data/coverage-pilot/videos.csv.gz
```

The command reads the screened Drive exceptions in drive-review.jsonl, recording pages in recordings/, CNN daily indexes in cnn/, and pages-2015.csv. Use --release with the original cnn-7.csv.gz to refresh that last file. videos.csv.gz retains the CNN identifiers and channel from the Fox project's Stanford videos.csv.gz for 2015 and the UTC rollover day. These private inputs and outputs are excluded from Git. The command rebuilds the pilot from those inputs, not the initial Drive screen.

- coverage-2015.csv retains every scheduled show-date. A blank index field means unknown. recording_starts includes every label starting in the expected hour, including other shows. An empty slot can also mean a program started earlier.
- evidence.csv records the strongest and second highest scores. The recording ID appears only for a supported match. The start can precede the document hour for multihour broadcasts.
- supplement.jsonl contains ten original Drive documents with source file, document number, printed date, analysis date and recording ID. date_corrected flags the one adjustment in the calendar. The documents retain export headers and are not in the CNN scraper schema.
- news-stream.jsonl contains two separately parsed CNN pages in the scraper schema. The published corpus is unchanged.

## Unified CNN transcript table and 16-program calendar

The local build of `data/zenodo/cnn-transcripts.parquet` contains 327,612 CNN website pages. It includes all feeds in the original exports. Use the table directly. No separate correction file needs to be joined.

Of 336,902 source positions, 6,202 contain short non-airing notices and 1,917 others are blank. Collapsing 2,140 repeated page positions leaves 326,643 original pages with text. The table includes 12 V6 restorations and 957 additional CNN pages that passed the date, heading and content checks below. These checks establish page identity and the presence of text. Completeness and verbatim accuracy can still vary.

- Use `url` for the page and `url_date`, `code` and `segment` for the CNN route. The parsed source date is `source_date`. The field `aired_date` corrects the year 3007 in cnn-5.7z row 59,589 to 2007 after checking the [CNN page](https://transcripts.cnn.com/show/cnr/date/2007-02-12/segment/04). When the program code is missing, we retain the URL date and identify the page by its full URL. There are 37 missing printed dates and 2,612 missing program headings. The calendar uses URL dates.
- `source` and `source_row` locate the actual text, counting from one after the CSV header or from the first JSON line. `original_rows` keeps all corresponding export positions, including blanks. An empty list indicates a newly added URL. `retrieved_at` records recovery time when available. No caption text is substituted for CNN website text.
- `wordcount` counts whitespace-separated tokens including speaker names and stage directions. `unclear_count` counts literal (INAUDIBLE) and (UNINTELLIGIBLE) markers regardless of capitalization. Zero means no explicit markers. Neither measure detects unmarked errors. There are 123,328 pages with at least one marker.
- `text_sha256` identifies the exact text and `same_text_as_url` points to the first identical body when a different page repeats it. There are 3,169 such repeats. Repeats can be separate broadcasts. The builder retains them, collapses the same page across exports only when its words agree after whitespace normalization, and stops on conflicting wording.

The December 22, 2026 check found 37,485 of 39,391 scheduled dates with text (95.16%). The calendar links 86,683 pages to these dates. The other pages fall outside the selected dates and codes. V6 accounted for 37,385 dates. The 100 additions comprise 80 Larry King Live dates, 13 Lou Dobbs Tonight dates, three Anderson Cooper 360 dates, two Lead dates, one American Morning date and one Fareed Zakaria GPS date. The published V6 archive is unchanged.

LACC captions independently support 59 new pages under the 20% rule below. For example, [The Situation Room on January 26, 2007](https://transcripts.cnn.com/show/sitroom/date/2007-01-26/segment/03) provides 7,974 words for two blank positions in export 5 (59,258 and 59,259). It shares 3,175 phrases with the recording against 1,057 for the closest competitor. Count one page. Another segment already represents that date.

Use one row per **scheduled program and Eastern date** in `data/zenodo/cnn-dates.csv`. Count all scheduled dates, including holidays and preemptions. This measures whether there is any website text for a regular show-date. Several segments can represent one date and a short segment can leave most of the broadcast missing. The schedule covers selected series during specified periods. It cannot establish which episodes actually aired or describe all CNN programming.

The [three evening schedules](src/cnn_transcripts/periods.csv) supply the 9,845 original dates. [Thirteen more shows and earlier Anderson Cooper dates](src/cnn_transcripts/additional_periods.csv) add 29,546 weekday or Sunday dates, with sources and program codes by period. Only the original periods include expected hours. American Morning starts at the January 7, 2002 title transition because earlier ltm pages include CNN Live This Morning and Mornings with Paula Zahn. The same code can cover several headings on a transition date. The Lead uses the code cg only in its own period because earlier pages can belong to Capital Gang.

- `cnn-rows.csv.gz` retains the original file and one-based row, URL key, date check, word count, text hash and pointer to the first exact repeat. CNN can publish material from several feeds. A page code cannot identify the feed on its own.
- `cnn-dates.csv` retains the original status. A date with any nonempty page other than a short non-airing notice is represented. An empty page takes priority over a notice when the date has no other text. An absent date has no matching page. The notice rule looks for DID NOT AIR in the subhead or first 200 body characters on pages under 100 words. It can miss other wording and misclassify an hour as a whole program.
- `cnn-shows.csv` splits those dates into mutually exclusive original text, V6 restorations, notice, empty and absent counts. The legacy audit column `new_candidate` counts formerly empty dates now represented by newly collected text. Use `with_text / expected` for coverage. The page count `n_transcripts` can exceed the number of dates.
- `cnn-1-rechecks.jsonl` links each original blank to its original CNN URL. `cnn-segments.jsonl` records one modern CNN route for each distinct unresolved blank key in export 5 plus the remaining scheduled empty keys in export 7. The positions array retains every corresponding source row. These checks omit pages already restored in V6. Both logs keep the review status and, when parsed, the page and retrieval time. They contain restricted text.
- A candidate needs a parsed date matching the URL and a program heading. In export 1 we also require the original program and date to agree. For the calendar we require a recognized heading for that show, an otherwise empty date, and text unique by SHA-256 across candidate and V6 bodies. Exact matching cannot detect edits or tell an encore from an accidental duplicate.

### Caption evidence

Use `data/lacc/cnn-YYYY.csv` for individual UCLA files. Each row retains the ZIP member, SHA-256, filename label and Eastern start converted from Pacific time. The clock field compares the filename with the local header and UTC hour. A missing or conflicting clock needs review. The source word count comes from the optional .wc companion. The words column counts whitespace-separated tokens in extracted caption lines, which can include commercials. Untimed dialogue contributes to words and has its own cue count. A decoding flag means UTF-8 required replacement characters. An original ZIP checksum is retained even for 2005, which has no CNN files.

The historical LACC extract has 24,108 dated CNN rows and one undated row. The original ZIPs have 24,988 files, including 23,430 with text. Matching by Pacific date and approximate historical show group leaves 863 files outside the old labels and 17 additional files within them. The grouping in [historical_label](src/cnn_transcripts/lacc_inventory.py) combines some series, including King weekend titles. This is a count reconciliation. It does not identify which individual files the old export used. On August 3, 2008 the Fareed Zakaria GPS file contains only headers even though its word-count companion says five.

For the three original programs, `cnn-evening.csv` preserves the scheduled starts and recording IDs. `cnn-archive.csv` inventories 76 Internet Archive recordings for 74 unresolved dates with matching labels and hours. `cnn-archive-matches.csv` compares those captions with same-day CNN pages. A recording label alone never fills a date. During the LACC overlap, seven of 19 unresolved evening slots have empty files. The best page for the other 12 is a special or CNN Presents. Only six clear the comparison rule below.

Compare distinct five-word sequences after lowercasing and extracting ASCII letters and digits. The best page maximizes the count of shared sequences with the recording. The comparison uses same-date nonblank, non-notice pages across program codes from export 5 for LACC and exports 5 through 8 for Internet Archive. LACC comparisons include the seven relevant V6 recoveries. The TPF header is a separate UCLA page reference and never enters the score. A missing score means no comparison. Ties have no winning row.

- The columns best_source and best_row locate the top V6 page, counting from one after the CSV header or from line one of recovered.jsonl. For an initial review, require shared ≥ max(100, 0.20 × phrases) and a recorded runner_up below that threshold.
- For new pages, recheck_line points to the line in cnn-segments.jsonl. Compare recheck_shared against the same threshold and require competing_shared below it. That competitor is the larger of the best V6 score and the second recheck score. If checking a V6 winner after new collection, also require recheck_shared below threshold when present. Keep the JSONL order fixed or rebuild comparisons.
- A unique match supports shared content. It cannot establish a complete episode, an original airing or a preemption. Adjacent hours can repeat material. On June 21, 2010 at 11 p.m., Anderson Cooper 360 shares 3,926 phrases with one segment and 3,917 with the second segment recovered in V6.

**2011 requires particular care.** Among files with agreeing clocks, at least 1,000 distinct phrases, a runner-up and a standard CNN TPF filename, median best overlap fell from 58.1% in 2010 to 17.7% in 2011. The best page still agrees with the UCLA filename on 1,991 of 2,035 files in 2011. The 20% rule selects 393, of which 391 agree. At 10% it selects 1,778, of which 1,769 agree. The header is available only for a selected subset and may itself contain mistakes. Inspect [July 4, 2011 at 10 p.m.](https://archive.org/details/CNNW_20110705_020000_Anderson_Cooper_360) alongside [CNN's special](https://transcripts.cnn.com/show/se/date/2011-07-04/segment/03) and UCLA member 2011-07-04_1900_CNN_Live_Event.txt. The raw UCLA text drops letters. Use the scores for review and retain source and year in language analyses.

### Rebuild the private inventory

Start with the eight original [V6](https://doi.org/10.5281/zenodo.25476484) exports and cnn-audit.zip in data/zenodo, the revision 2 calendar in data/calendar and authorized lacc-YYYY.zip files in a private directory. Use the sibling lacc and archive_news_cc checkouts. Set LACC_DIR to the private ZIP directory. The two recover_blanks commands contact CNN and resume from their logs. The first caption_evidence command downloads only missing recording pages. All other comparisons use local inputs.

```sh
unzip -o data/zenodo/cnn-audit.zip cnn-index.csv.gz -d data/zenodo
.venv/bin/python -m cnn_transcripts.inventory
.venv/bin/python -m cnn_transcripts.expand_calendar
.venv/bin/python -m cnn_transcripts.recover_blanks
.venv/bin/python -m cnn_transcripts.recover_blanks --segments
.venv/bin/python -m cnn_transcripts.unify
.venv/bin/python -m cnn_transcripts.expand_calendar --review
export PYTHONPATH=../lacc
.venv/bin/python -m cnn_transcripts.lacc_inventory "$LACC_DIR" 2005 2006 2007 2008 2009 2010 2011 2012
.venv/bin/python -m cnn_transcripts.lacc_inventory --rechecks "$LACC_DIR" 2006 2007 2008 2009 2010 2011 2012
.venv/bin/python -m cnn_transcripts.lacc_inventory --history ../lacc/coverage
uv run --no-sync --with ../archive_news_cc python -m cnn_transcripts.caption_evidence
uv run --no-sync --with ../archive_news_cc python -m cnn_transcripts.caption_evidence --compare "$LACC_DIR/cnn-pages.sqlite"
```

The SQLite index is a disposable copy of V6 text. Rebuild it from scratch if the input release changes. Keep all text and raw sources private.
