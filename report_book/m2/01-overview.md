# Milestone 2: hierarchical parsing and standardization

Milestone 2 turns each publication's multi-version LaTeX sources into reusable content elements, a version-specific hierarchy and unified bibliography records. This chapter reports Group 10's completed consolidated export and its actual measured benchmark. The M1 chapters are preserved as a separate snapshot and analysis.

## Scope and evidence

The input scope is cohorts **0001–0200**, partitioned into four non-overlapping member ranges. The preparation step checks every cohort ID, publication/version identity, member assignment and numerical aggregate across the supplied CSV/JSON files. The statistics and performance pages calculate their tables and figures during compilation from a compact, integrity-checked projection of those sources.

The primary sources are the [final group export](https://drive.google.com/drive/folders/1vVUHn52LH-GTjs_nr-P5vyKgGnDXkEsZ), under `merged-m2-group10-full-cohorts-0001-0200/`, and the [measured benchmark](https://drive.google.com/drive/folders/1Aon9BATTTOSKaKxECLxxwyzPiZXMp9Tq). `GROUP_MERGE_COMPLETE.json` is matched to the SHA-256 of `manifest.json`; referenced source files are checked before preparing report inputs.

:::{important} Structural verification is a bounded claim
The merge marker states `verified=true`, while the merged summary states `dataset_ready=false`. The merge's verification scope covers source markers/metadata, schema, row counts, CSV/JSON consistency and copied bytes. Cohort ZIP verification is inherited from member processing and was not independently repeated by the report. Neither flag certifies complete semantic interpretation of every paper. Partial results remain partial.
:::

## Processing architecture

![M2 processing: verified source evidence, bounded root/include processing, strict and partial paths, bibliography aliases, union, validation and export.](pipeline.svg)

The native parser constructs a strict interpretation when supported LaTeX semantics can be established. A separate, opt-in recovery/coverage-first path consumes paired source and strict evidence. It can retain useful body regions without weakening the strict success gate. Final records therefore distinguish `strict_success`, `partial_success`, `failed` and `diagnostic_only`.

## Three exported tables

- **elements:** publication-scoped content records with `element_id`, `arxiv_id`, `kind` and `content`. Normalized repeated content can share an ID across versions. Document roots retain version identity where required by the implementation.
- **hierarchy:** version-specific links with `arxiv_id`, `version`, `element_id` and `parent_id`. Reusing an element does not erase its position in each version's tree.
- **bibtex:** publication-scoped references with a canonical `citation_key`, type and available bibliographic fields. Missing title, authors, year, DOI, journal or URL are retained as missing rather than guessed.

The inspected native Arrow schema makes identity fields non-null; `elements.content` and bibliography descriptive fields can be nullable. Validation checks exact columns, identities, ownership, hierarchy links/cycles and bibliography keys before writing and reading back the tables.

Continue with [methodology](02-pipeline.md), [dataset statistics](03-statistics.ipynb), [performance](04-benchmark.ipynb), [limitations](05-limitations.md) and [reproducibility](data-contract.md).
