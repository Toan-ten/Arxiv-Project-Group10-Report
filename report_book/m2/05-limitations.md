# Limitations, reproducibility and discussion

## Structural verification versus semantic correctness

The final group export is complete for the documented cohort scope and carries a verified merge marker. Its summary still declares `dataset_ready=false`. The marker's bounded verification scope must not be expanded into a claim that all LaTeX has been interpreted correctly or that every publication has a strict body parse.

Four final outcomes are kept separate. Strict success is the native parser's accepted path. Partial success includes useful recovered body content under a weaker contract. Failed records include different original conditions, including valid no-TeX/source-unavailable cases. Diagnostic-only records have evidence but no qualifying exported body. The statistics chapter displays their original-status cross-tabulation so these meanings remain visible.

## Recovery and representation limits

Unknown macros, dynamic package behavior, ambiguous roots, unsupported environments and heterogeneous bibliography formats remain sources of incomplete interpretation. Recovery may retain opaque or literal source spans in sidecars instead of claiming they are normalized prose. A partial body is not a complete reading of the document, and unresolved citation diagnostics are not automatically resolved by the bibliography union.

The `quality` field is a source label, not a measured accuracy score. The group merge does not supply a manually annotated semantic evaluation set. No precision/recall or correctness percentage is invented from structural validation.

Publication-level coverage is computed over the version records actually supplied. A contiguous sequence from v1 to the largest recorded revision does not prove that no later revision existed outside the snapshot. M1 and M2 snapshots may represent different collection stages; the report does not silently overwrite or reconcile M1 results.

## Benchmark interpretation

The primary benchmark is reconstructed from measured per-cohort and per-member records. Summed cohort wall time measures accumulated work; it is not the elapsed duration of four parallel member sessions. Differences in version count, document structure, retries, recovery and hardware/runtime conditions limit causal comparisons between members.

RSS is sampled every 100 ms across the coordinator and descendants. Shared pages may be counted more than once and short peaks may be missed. The group statistic is the maximum observed sample, not a sum of independent peaks or an exact system-wide memory maximum. Average memory and peak disk usage are not available.

The storage sum for twelve member-output files differs from the storage of the three consolidated group files. Their scopes and units are reported separately. CPU-only Google Colab execution is not independently established by the supplied resource summaries; runtime configuration evidence is still required.

## Missing deduplication instrumentation

Before-deduplication element and bibliography counts were not independently measured. Hierarchy edges cannot be used as a substitute without proving the relationship between version-local occurrences, structural nodes and deduplicated elements. Bibliography recovery also makes strict-only per-version counters an incomplete denominator.

A future run should record, for the same closed publication/version scope, normalized occurrences before identity allocation, accepted distinct union rows, bibliography entries from all admitted sources, rejected/unresolved records and the exact parser/recovery fingerprints. These counters must be recorded prospectively or reconstructed from defensible complete intermediate evidence, not extrapolated from final storage size.

## Reproduction boundary

The report preparation step verifies available source checksums, reconciles CSV/JSON identities and counters and produces a small path-free bundle. It reads only the `kind` column in bounded batches when `elements.parquet` is supplied. The report's checked-in bundle supports offline CI without downloading large Parquet or private Drive files.

For this report, the full `elements.parquet` SHA-256 and row count were independently checked. Other table row totals are cross-checked between the group marker, manifest, member metadata and benchmark records; those full Parquet bytes and underlying cohort ZIPs were not independently rehashed by this report. This limitation is recorded explicitly rather than hidden by the word verified.

See [data preparation and build instructions](data-contract.md) for exact source files, environment variables, checksum receipts and commands. No parser pipeline is executed during preparation or compilation.
