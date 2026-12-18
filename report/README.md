# Filter 1 report page

`index.html` is a self-contained presentation and data explorer of the filter-1 work: pilot agreements,
experiments 1-6 and the full run over six databases, with database toggles, the funnel, duplicates matrix,
model votes, and every record with its abstract and the three model rationales.

```bash
python report/build_data.py         # rebuild report/data/*.json from data/ and results/full_run/
cd report && python3 -m http.server # then open http://localhost:8000
```
