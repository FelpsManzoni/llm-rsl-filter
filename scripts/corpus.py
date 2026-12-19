"""Shared corpus building for the database converters: IDs, exact-duplicate removal, output files."""
from __future__ import annotations

import csv
import re
from pathlib import Path

PAPER_COLUMNS = ["paper_id", "title", "abstract", "keywords"]
DUPLICATE_COLUMNS = ["duplicate_of", "matched_on", "source_id", "doi", "year", "title"]
NO_ABSTRACT_COLUMNS = ["paper_id", "source_id", "doi", "year", "document_type", "title"]


def has_abstract(abstract: str) -> bool:
    text = abstract.strip()
    return bool(text) and not text.lower().startswith("[no abstract")


def norm(value: str | None) -> str:
    return re.sub(r"[^a-z0-9]", "", (value or "").lower())


def _year(value: str | None) -> int | None:
    match = re.search(r"\d{4}", value or "")
    return int(match.group()) if match else None


def load_existing(corpus_dirs: list[Path]) -> tuple[dict[str, str], dict[str, list[tuple[int | None, str]]]]:
    """DOI -> paper_id and normalized title -> [(year, paper_id)] of corpora already screened."""
    dois: dict[str, str] = {}
    titles: dict[str, list[tuple[int | None, str]]] = {}
    for corpus in corpus_dirs:
        with (corpus / "metadata.csv").open(encoding="utf-8", newline="") as handle:
            meta = {row["paper_id"]: row for row in csv.DictReader(handle)}
        # Records set aside before screening (no abstract, not a publication) still count: they were found there.
        for name in ("papers.csv", "no_abstract.csv", "not_publication.csv"):
            if not (corpus / name).exists():
                continue
            with (corpus / name).open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    info = meta.get(row["paper_id"], {})
                    if info.get("doi"):
                        dois.setdefault(info["doi"].lower(), row["paper_id"])
                    titles.setdefault(norm(row["title"]), []).append((_year(info.get("year")), row["paper_id"]))
    return dois, titles


def build_corpus(
    records: list[dict[str, str]],
    id_prefix: str,
    id_width: int = 5,
    start_id: int = 1,
    drop_duplicates: bool = True,
    against: list[Path] | None = None,
) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Assign IDs, drop exact duplicates and set aside papers without an abstract.

    Returns (papers, metadata, duplicates, no_abstract). A paper without an abstract (empty or
    "[No abstract available]") keeps its ID and metadata but is not screened: it is excluded and
    listed in no_abstract so the count can be reported. Duplicates are checked first.

    Each record has title, abstract, keywords, doi, year, source_id plus any metadata fields.
    Inside one database a duplicate has the same DOI, or the same title and abstract.
    Against earlier databases (`against`) it has the same DOI, or the same title with a year at most
    one apart (abstracts differ in formatting between databases, e.g. copyright lines).
    """
    other_dois, other_titles = load_existing(against or [])
    seen: dict[str, str] = {}
    papers: list[dict[str, str]] = []
    metadata: list[dict[str, str]] = []
    duplicates: list[dict[str, str]] = []
    no_abstract: list[dict[str, str]] = []
    next_id = start_id

    for record in records:
        doi = record.get("doi", "").strip().lower()
        title_key = norm(record["title"])
        keys = [f"title+abstract:{title_key}|{norm(record['abstract'])}"] + ([f"doi:{doi}"] if doi else [])
        match: tuple[str, str] | None = None
        if drop_duplicates:
            hit = next((k for k in keys if k in seen), None)
            if hit:
                match = (seen[hit], hit.split(":", 1)[0])
            elif doi and doi in other_dois:
                match = (other_dois[doi], "doi (other database)")
            else:
                year = _year(record.get("year"))
                for other_year, other_id in other_titles.get(title_key, []):
                    if title_key and (year is None or other_year is None or abs(year - other_year) <= 1):
                        match = (other_id, "title (other database)")
                        break
        if match:
            duplicates.append(
                {"duplicate_of": match[0], "matched_on": match[1]}
                | {k: record.get(k, "") for k in ("source_id", "doi", "year", "title")}
            )
            continue

        paper_id = f"{id_prefix}{next_id:0{id_width}d}"
        next_id += 1
        for key in keys:
            seen[key] = paper_id
        metadata.append(
            {"paper_id": paper_id}
            | {k: v for k, v in record.items() if k not in ("title", "abstract", "keywords")}
        )
        if not has_abstract(record["abstract"]):
            no_abstract.append({"paper_id": paper_id} | {k: record.get(k, "") for k in NO_ABSTRACT_COLUMNS[1:]})
            continue
        papers.append({"paper_id": paper_id} | {k: record[k] for k in ("title", "abstract", "keywords")})
    return papers, metadata, duplicates, no_abstract


def write_csv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
