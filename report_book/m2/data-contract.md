# Source data and reproducible compilation

## Authoritative inputs

The final export is in the [Group 10 final folder](https://drive.google.com/drive/folders/1vVUHn52LH-GTjs_nr-P5vyKgGnDXkEsZ), under `merged-m2-group10-full-cohorts-0001-0200/`:

- `GROUP_MERGE_COMPLETE.json`, `manifest.json`, `source_members.json`;
- `version_results.csv`, `version_results.json`;
- `benchmark_summary.json`, `benchmark_by_member.json`;
- `elements.parquet` for the element-kind distribution; `bibtex.parquet` and `hierarchy.parquet` are optional additional local inputs for full file checksum/row-count verification;
- `member_manifests/` remains underlying merge provenance; it is not replaced or modified by the report.

The [actual benchmark folder](https://drive.google.com/drive/folders/1Aon9BATTTOSKaKxECLxxwyzPiZXMp9Tq) supplies `benchmark_group10_m2.json`, `per_member_benchmark.csv`, `per_cohort_benchmark.csv` and `benchmark_limitations.md`. These measurements are primary for time/RSS/storage, rather than the count-oriented merge summary.

## Prepare local paths

Download/copy completed source files into two local directories outside Git. Do not point the script at a directory being written by a live campaign. Large Parquet, archives and raw/private paths must not be committed.

With the report venv and Node/npm available, run from the report repository root:

```powershell
$env:M2_MERGED_DIR = 'C:\path\to\merged-m2-group10-full-cohorts-0001-0200'
$env:M2_BENCHMARK_DIR = 'C:\path\to\actual-benchmark'
.venv\Scripts\python.exe scripts/prepare_m2_final.py
.venv\Scripts\python.exe scripts/validate_report.py
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts/build_report.py --fresh
.venv\Scripts\python.exe scripts/preview_report.py --port 8000
```

Alternatively pass `--merged-dir`, `--benchmark-dir` and `--output` directly. Source paths are configuration, never hardcoded personal directories. Preparation uses Python/PyArrow declared in `report_book/requirements.txt`, streams SHA-256 checks and projects only `kind` from available `elements.parquet` in batches of 65,536 rows. It never calls a crawler/parser or downloads data.

## Compact, publishable inputs

Preparation creates `report_book/data/m2_final/` with:

- `merge.json`: bounded verification scope, table totals, cohort ranges, storage and available Parquet checks;
- `benchmark.json`, `members.csv`, `cohorts.csv`: actual measurements with private paths removed;
- `versions.csv.gz`: path-free per-version identity/outcome/quality projection;
- `element_kinds.csv`: batch-computed kind counts;
- `receipt.json`: original source SHA-256 values, source-folder links, transformation description and checksums of the compact inputs.

The receipt is checked before compilation. Existing compact inputs are backed up under ignored `.report-build/final-input-backups/` when regenerated. No raw error messages, student-ID fields, Drive paths or large scientific payloads are copied into the report bundle. To build from another prepared bundle, set `M2_REPORT_INPUTS` to its directory; it must have a valid receipt.

## Checks and meanings

The preparation step rejects duplicate versions, missing/overlapping cohort ranges, marker/manifest checksum disagreement, CSV/JSON mismatch, member/cohort/group count inconsistencies, wrong success-rate denominators and inconsistent wall/RSS/storage aggregation. An available local Parquet is checked against its declared size, full SHA-256 and row count.

Compilation reads the compact inputs, calculates rates/publication coverage and renders tables and interactive plots. Notebook execution errors are not suppressed. The M2 notebooks disable execution cache; CI builds from a fresh output directory. Saved outputs and pasted screenshots do not supply the statistical figures.

The earlier `import_m2_snapshot.py` supports a different, historical seven-file benchmark snapshot. It is not used to reinterpret this final group format. Before-deduplication counts and unverified CPU-only execution remain unavailable; absent data is never changed into zero.

Preview: `http://127.0.0.1:8000/Arxiv-Project-Group10-Report/overview-1/`. Build output is `report_book/_build/html`; only that directory is uploaded by CI. Report source, data preparation evidence and large external inputs have separate roles.
