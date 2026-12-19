"""Fetch abstracts and keywords from the Springer Nature Meta API for the DOIs of Springer Link exports.

The Springer Link CSV export has no abstract. The API key is read from SPRINGER_API_KEY or from
~/.config/springer_meta_api_key and is never written anywhere.
Run as: python -m scripts.fetch_springer_meta --input-csv a.csv b.csv --output-csv data/springer/springer_meta.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.springernature.com/meta/v2/json"
BATCH = 20


def api_key() -> str:
    key = os.environ.get("SPRINGER_API_KEY") or ""
    path = Path.home() / ".config" / "springer_meta_api_key"
    if not key and path.exists():
        key = path.read_text().strip()
    if not key:
        raise SystemExit("Set SPRINGER_API_KEY or write the key to ~/.config/springer_meta_api_key")
    return key


def text(value) -> str:
    """The API gives the abstract as a string or as nested {'h1':..., 'p': [...]} objects."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return " ".join(text(v) for v in value)
    if isinstance(value, dict):
        return " ".join(text(v) for k, v in value.items() if k != "h1")
    return ""


def fetch(dois: list[str], key: str) -> dict[str, dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    for i in range(0, len(dois), BATCH):
        chunk = dois[i:i + BATCH]
        query = " OR ".join(f'doi:"{d}"' for d in chunk)
        url = f"{API}?{urllib.parse.urlencode({'q': query, 'p': BATCH, 'api_key': key})}"
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "llm-rsl-filter/1.0"}),
                                            timeout=60) as response:
                    data = json.load(response)
                break
            except Exception as error:  # noqa: BLE001 - retry any network/API error, then give up on the batch
                if attempt == 3:
                    print(f"batch {i // BATCH} failed: {type(error).__name__}")
                    data = {"records": []}
                time.sleep(2 * (attempt + 1))
        for record in data.get("records", []):
            doi = (record.get("doi") or "").lower()
            if doi:
                found[doi] = {"doi": doi, "abstract": " ".join(text(record.get("abstract")).split()),
                              "keywords": "; ".join(record.get("keyword") or [])}
        time.sleep(0.5)
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--input-csv", required=True, nargs="+")
    parser.add_argument("--output-csv", required=True)
    args = parser.parse_args()
    dois: list[str] = []
    for path in args.input_csv:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            dois += [r["Item DOI"].strip().lower() for r in csv.DictReader(handle) if r["Item DOI"].strip()]
    dois = sorted(set(dois))
    found = fetch(dois, api_key())
    rows = [found.get(d, {"doi": d, "abstract": "", "keywords": ""}) for d in dois]
    with open(args.output_csv, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, ["doi", "abstract", "keywords"])
        writer.writeheader()
        writer.writerows(rows)
    print(f"DOIs: {len(dois)}, found: {len(found)}, with abstract: {sum(1 for r in rows if r['abstract'])}")


if __name__ == "__main__":
    main()
