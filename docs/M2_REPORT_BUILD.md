# Final M2 report: evidence, build and delivery

## Scope

The M2 report is written in Vietnamese, consistent with M1, and extends the existing report repository. M1 source/data, the landing page, appendix, M1 tests and poster are preserved from main. The report branch incorporates main through a normal merge; no published history is rewritten. After the team merged foundation PR #7, the actual-data update continues on `docs/m2-final-data-20261204` with a separate PR. The source/parser repository is read-only.

The previous M2 placeholders are superseded by `report_book/data/m2_final/`, a small curated source-data bundle. Raw Drive metadata, error messages, large Parquet and download-confirmation pages remain in ignored `.report-build/`. No parser/crawler, M3 matching, predictions or MRR evaluation runs during report preparation or compilation.

## Sources and reconciliation

The authoritative final merge is `merged-m2-group10-full-cohorts-0001-0200/` in the user-supplied final Drive folder. Actual timing/RSS/storage comes from the separate benchmark Drive folder. Public provenance links and SHA-256 values are retained in the bundle receipt and the Book reproducibility page.

Preparation verifies:

- `GROUP_MERGE_COMPLETE.json` against the full SHA-256 of `manifest.json`;
- source CSV/JSON and metadata files against the manifest;
- 200 unique cohorts, non-overlapping four-member ranges and member ownership;
- 20,000 publications and 32,257 unique version identities; CSV/JSON agreement;
- four outcome counts across versions, member summaries and cohort measurements;
- all final table totals across marker, manifest, source members and benchmark;
- wall/active sums, publication-weighted mean time, maximum RSS and member storage across cohort/member/group records;
- available local Parquet file sizes, SHA-256, row counts and projected kind counts.

For this update only `elements.parquet` was downloaded, streamed to ignored storage, fully SHA-256 checked and profiled with `kind` projection in 65,536-row batches. It has 20,000 row groups and 8,925,857 rows. The other full Parquet files and underlying ZIP evidence were not independently rehashed here. Their declared rows are cross-checked in metadata; the Book states that boundary.

The merge marker is verified while `dataset_ready=false` remains visible. The report does not convert structural validation, partial export or a quality label into semantic accuracy. Missing before-dedup counts remain not measured. CPU-only Colab remains independently unverified.

## Reproduction

Install the report environment from `requirements-dev.txt`; this includes `report_book/requirements.txt` with PyArrow 26.0.1 for preparation. Use a separate environment from any poster-specific root pins. Node 22.17.0/npm and Python 3.14.1 were used locally; Jupyter Book remains 2.1.7.

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe scripts/prepare_m2_final.py --merged-dir <completed-merge> --benchmark-dir <actual-benchmark>
.venv\Scripts\python.exe scripts/validate_report.py
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts/build_report.py --fresh
.venv\Scripts\python.exe scripts/preview_report.py --port 8000
```

`M2_MERGED_DIR` / `M2_BENCHMARK_DIR` are alternatives to CLI source paths. `M2_REPORT_INPUTS` selects a prepared compact bundle during compilation. A normal clone already contains the compact input bundle; CI does not download external scientific data. Preparation backs up prior bundles in `.report-build/final-input-backups/`. Generated CSV uses canonical LF and bundle-local Git attributes preserve exact bytes on Windows/Linux, because receipt hashes must survive checkout.

Full source filenames and measurement caveats are documented in `report_book/m2/data-contract.md`. Raw data is not required for ordinary Book builds from the checked-in compact bundle.

## Verification performed

- Report tests: `python -m pytest tests -q --basetemp=.report-build/pytest-final-m2-portable`: **23 passed**.
- Source evidence checks: three selected synthetic tests from `test_m2_coverage_first.py`, covering native-kind/schema conformance, prose/math reconstruction and own-version citation diagnostics: **3 passed, 17 deselected**. Bytecode/cache writes were disabled and temp files placed under report `.report-build`; source worktree remains unchanged. No corpus parsing was rerun.
- Validator: **17 TOC pages, 35 notebook code cells, 19 local links**, final bundle receipt valid.
- `pip check`: no broken requirements.
- Clean HTML build `.report-build/20261204T160902577532Z`: **exit 0**, six executed notebooks/35 cells, six Plotly outputs and twelve M2 tables generated from data during compilation. Whole Book: 40 tables, eight Matplotlib PNGs; **543 HTML links/assets passed**.
- Theme metadata warning `extra key ignored: multiple` remains non-fatal; strict build returns 0. Theme choice is unchanged from main; custom CSS is scoped to M2.
- Browser check `.report-build/browser_final_m2.py`: English pages, loaded architecture SVG, all six charts, real-number tables, hover/zoom, mobile navigation and dark mode passed. Viewport/document width is 390/390 px; no page errors. Screenshots/results stay in ignored `.report-build/final-m2-screenshots/` and `browser-final-m2-results.json`. A wide benchmark table was split into workload/time/resource tables after visual review.

## Remaining evidence limits

Before-union element/BibTeX counts were not measured, so no dedup savings are invented. Independent CPU-only setup evidence, average RSS, peak disk and a real elapsed clock across parallel member sessions remain unavailable. Member-output storage and consolidated-group storage are separate quantities. Source/runtime releases may vary by campaign; the inspected code commit is not substituted for provenance of every produced record.

The new actual-data PR is opened after local verification. CI runs on its head, uploads generated HTML and skips deploy; only main may deploy Pages. No merge or publishing action is included in this task.
