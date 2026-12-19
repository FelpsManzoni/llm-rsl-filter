# Springer Nature Link: search strategy, caveats and references (filter 1, full run)

Status 2026-12-11: final exports screened (see "Final exports" below and `results/full_run/README.md`). The merge
table of the first version and the recall estimate are kept as the record of the decision.

## Search

- First search: the three concept blocks in the Keywords field, about 42,000 records. Springer's Keywords field
  searches title, abstract and full text, and Advanced Search has no title-and-abstract-only field. This search was
  used only to assess the breadth of the query.
- Two complementary searches, 2016-2026, each requiring one core concept in the title; the Springer screening set is
  their union:
  - **Software engineering in the title** (AI/ML and empirical-methods blocks in Keywords): 875 reported on screen,
    1,000 rows exported (`Springer_Export_Dec_EngTitle.csv`, sha256 `45aaec7403c5ad0e69a5e0fdfdf1a346e575d125c854fe1b6af3333db4480922`).
  - **AI/ML in the title** (software engineering and empirical-methods blocks in Keywords): 1,000 rows exported
    (`Springer_Export_Dec_AITitle.csv`, sha256 `001a6d42bcddc7e0b84b441c35c6116bc8dd55d83760ef7bdc4f17cda0e06f89`); on-screen count to be recorded.
- Tested alternative, **both blocks in the title**: 66 records. Not adopted (see recall estimate).

## Merge of the two exports (first version)

| | Records |
|---|---|
| Software engineering in title (file) | 1,000 (875 reported) |
| AI/ML in title (file) | 1,000 |
| In both (same DOI) | 28 |
| Unique Springer records | 1,972 |
| Already in Scopus, ACM, IEEE, Engineering Village or Web of Science | 107 (102 same DOI, 5 same title) |
| New | 1,865 (1,038 conference papers, 825 articles, 2 proceedings volumes) |

Every record has a DOI, so merging was by DOI; the normalized title + year rule for records without a DOI was not
needed. Only 5% are already in the corpus (Engineering Village 83%, Web of Science 58%): only one concept must be in
the title, the others anywhere in the full text (785 software engineering titles have no AI/ML term, 730 AI/ML titles
have no software engineering term), so a lower inclusion rate is expected.

## Final exports (screened)

The author re-exported both searches under the 1,000-row limit: software engineering in the title 875 rows (one
file), AI/ML in the title 3,165 rows (four year-range files: 2026 718, 2025 640, 2023-2024 848, 2016-2022 959).
Hashes and the conversion commands are in `data/springer/README.md`.

| | Records |
|---|---|
| Rows exported | 4,040 |
| In both searches (same DOI) | 56 |
| Unique Springer records | 3,984 |
| Found in the Meta API / with abstract / with keywords | 3,964 / 3,922 / 3,617 |
| Duplicates (48 within Springer, 160 already in an earlier database) | 208 |
| No abstract (excluded, counted) | 53 |
| Screened | 3,779 (1,971 articles, 1,658 conference papers, 149 chapters, 1 reference work entry) |
| Final: include / exclude / manual review | 237 / 3,591 / 4 |

Caveats 1 and 2 below are resolved: abstracts come from the Springer Nature Meta API (DOIs in batches of 20 per call,
about 200 calls for all records, within the daily limit), and no export reached 1,000 rows. Caveat 3 still applies.
Only the software engineering export contains chapters, books, collections, reference work entries and proceedings
volumes; the AI/ML exports have only articles and conference papers, which suggests a content-type filter was set
in one search and not the other (to be confirmed by the author).

## Caveats

1. **No abstracts or keywords in the Springer CSV export.** Under the no-abstract rule every record would be excluded.
   Abstract coverage of free sources on 40 new Springer DOIs: Crossref 5/40 (~12%), OpenAlex 9/40 (~22%), Semantic
   Scholar 6/20 (possibly understated by rate limits). Proposed source: Springer Nature Meta API (free key).
2. **Exports capped at 1,000 rows.** Both files have exactly 1,000 rows (Springer's export limit), while 875 was
   reported for the software engineering search. Check both on-screen counts; export by year range when above 1,000.
3. **Recall of title-restricted searches (estimate).** On the titles of the 460 papers included so far (Scopus, ACM,
   IEEE, Engineering Village): both blocks in the title 44 (~10%), AI/ML in the title 167 (36%), software engineering
   in the title 106 (23%), either block 229 (~50%). The two-search union is expected to miss about half of the eligible
   Springer studies, both-in-title about 90%. Only part of the search blocks was used (terms visible in the Engineering
   Village query), so these are lower bounds; recompute with the exact Springer query.
4. **Mitigation.** Scopus indexes most Springer journals and Lecture Notes proceedings by title and abstract, so many
   studies missed by the title restriction are already in the corpus through Scopus.

## References

- Li, Z. and Rainer, A. (2022). Academic Search Engines: Constraints, Bugs, and Recommendations. arXiv:2211.00361
  [cs.SE]; A-TEST workshop, ESEC/FSE 2022. Springer Link keyword and abstract search no longer available; title is
  the only field-specific search; title search ignores Boolean operators unless a term is quoted.
- Gusenbauer, M. and Haddaway, N. R. (2020). Which academic search systems are suitable for systematic reviews or
  meta-analyses? Research Synthesis Methods 11(2), 181-217, doi:10.1002/jrsm.1378. 28 systems evaluated; only about
  half recommended without substantial caveats (check its Springer Link verdict before citing).
- Example of a review reporting the same limit: Adaptive user interfaces in systems targeting chronic disease: a
  systematic literature review, User Modeling and User-Adapted Interaction (2023), doi:10.1007/s11257-023-09384-9.
- Springer Link help guide (Saint Mary's University library, https://www.smu.ca/webfiles/SpringerLink.pdf): Basic
  Search covers title, abstract and full text.
