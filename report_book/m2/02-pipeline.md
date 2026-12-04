# Parsing, normalization and cross-version union

## Evidence boundary

The implementation review covers `src/m2/{latex,parser,bibliography,runner}.py`, the root/include modules, `scripts/m2_coverage_first.py` and their focused tests in the code repository. The local code snapshot inspected for this update is `f8b1574`; it is a review anchor, **not** an inferred runtime SHA for every member campaign. The final export combines strict evidence and recovery outputs, including cross-campaign member merges. Their verification guarantees must not be replaced by a claim that every record came from one clean parser run.

No parser or recovery pipeline is invoked by report compilation.

## 1. Root selection and transitive file resolution

The strict path searches for a supported document root containing `\documentclass`, using document-role and include-graph evidence rather than simply picking the first `.tex` filename. Multiple plausible independent roots, unsafe paths and unsupported document boundaries can produce an explicit failure.

Starting at the selected root, the resolver follows supported `\input` and `\include` references in source order, including transitive dependencies. Bounded static handling covers supported search-path declarations and related include forms. Comments and literal/verbatim contexts are treated separately so a commented-out command is not executed as a dependency. Repeated includes preserve their occurrence order while the included-file inventory identifies the files read.

Files outside this reachable interpretation are excluded from the parsed document; the source corpus is not deleted or rewritten. Dynamic TeX execution, arbitrary packages and ambiguous root arrangements are not claimed to be fully supported.

## 2. Hierarchy and content units

A version begins with a document root. Sectioning commands establish nested headings; paragraphs and supported structural components organize content underneath them. Itemized, enumerated and description lists retain list/item structure instead of being flattened into one sentence.

The parser separates prose sentences, display mathematics and figure/table blocks. Sentence splitting accounts for supported mathematical, citation, abbreviation and literal contexts. Figure/table handling preserves meaningful captions and scientific commands within its supported normalization rules; it does not reconstruct image pixels removed from the M1 source archive.

Acknowledgements and appendices remain part of the document where the source structure is supported. Bibliography regions are extracted separately and excluded from the body hierarchy. An unknown macro or unverified environment can prevent strict interpretation; preserving a raw span is not the same as interpreting it correctly.

Focused implementation tests reviewed include `test_m2_root_include_round2b.py` (root ambiguity, include ordering and search paths), `test_m2_caption_normalization.py` (bounded caption expansion, mathematics, citations and labels), and the parsing/list/reference tests. These are code-review evidence; a completed dataset does not inherit semantic accuracy merely because fixture tests exist.

## 3. Formatting and mathematics normalization

Supported formatting wrappers and layout commands are removed or normalized while meaningful text, equations and citations are retained. Literal macro expansion is bounded: cyclic, dynamic or context-dependent expansions must not be silently interpreted as known scientific content.

Inline mathematics is represented consistently using inline delimiters; supported display-math environments are normalized into block-formula elements. The implementation protects literal/verbatim regions and does not claim equivalence for every possible TeX construction. Normalization notes and unresolved source evidence are retained for review.

## 4. Bibliography extraction and citation-key unification

The implementation reads supported `.bib` resources and explicit `thebibliography`/`\bibitem` material, with bounded `.bbl` handling and recovery paths. Available fields are extracted without inventing missing metadata. A reference-only recovery can therefore succeed even if the body cannot pass the strict gate.

Within a publication, duplicate references across versions are merged using the implemented identity rules. Complementary fields are unioned; conflicting observed values are recorded. Canonical key selection is deterministic in version order, with strict evidence prioritized over recovered bibliography where applicable. A first retained field or key is a reproducibility choice, not independent proof that the value is correct.

Each version receives an alias map. Supported `\cite` forms are rewritten only when the key has evidence in that version and maps to an existing canonical entry. Unknown citations are not resolved by borrowing unrelated evidence from another version. Wildcard `\nocite{*}` is retained under its explicit policy and is not interpreted as proof of every entry's use.

## 5. Strict parsing versus partial body export

The opt-in coverage-first adapter consumes verified paired strict/recovery evidence and checks source fingerprints, strict payload identity and source spans. It does not rerun the native parser or change native checkpoints. Existing strict successes remain strict; useful recovered body regions receive a separate partial contract.

In the inspected `coverage-first-partial-v1` adapter, prose fragments, citations and inline mathematics are reassembled into sentence candidates. Supported headings, components, lists, figures and block mathematics use native kinds. Opaque/literal regions can remain in sidecars while being excluded from interpreted body elements. A modest non-bibliography body gate is required: at least 20 prose words, or at least 5 words together with a substantive formula/figure region. This gate indicates useful exported content; it is not a semantic correctness threshold.

`test_m2_coverage_first.py` explicitly checks unknown science retention in sidecars, own-version citation diagnostics, literal citation protection, rejection of raw-only/heading-only/reference-only bodies, source-span validation and deterministic cross-version IDs. Missing citation evidence remains diagnostic. The final `diagnostic_only` outcome exports no qualifying body; a `failed` final label can also retain a valid no-TeX or source-unavailable condition from the original record.

## 6. Element deduplication and publication

Element identity is assigned after the supported cleanup/normalization steps. Unchanged normalized content can share a publication-scoped `element_id`, while hierarchy edges retain version-specific placement. Partial elements are admitted through their own validated adapter; strict status is not upgraded because recovery produced nodes.

The native runner validates ownership, columns, unique keys, hierarchy references/cycles and document roots, then writes and reads back flat Parquet tables. Member finalization and the group merge add bounded schema/count/checksum verification. That structural pipeline does not prove that every equation, section boundary, sentence or reference was interpreted correctly.

Before-union element and BibTeX counts were not independently measured in the supplied benchmark. The report consequently does not estimate deduplication savings from hierarchy edges, final table sizes or the number of versions.
