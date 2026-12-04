"""English M2 analysis, executed from the verified, compact offline inputs."""
from collections import Counter
from functools import lru_cache
import hashlib
from html import escape
import json
import os
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from IPython.display import HTML, display

DEFAULT_INPUTS = Path(__file__).resolve().parents[1] / "data/m2_final"
STATES = ["strict_success", "partial_success", "failed", "diagnostic_only"]
COLORS = ["#0e7490", "#d97706", "#be123c", "#64748b"]


@lru_cache(maxsize=1)
def load():
    folder = Path(os.environ.get("M2_REPORT_INPUTS", DEFAULT_INPUTS))
    receipt = json.loads((folder / "receipt.json").read_text(encoding="utf-8"))
    for name, expected in receipt["outputs_sha256"].items():
        if Path(name).name != name or hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"M2 input integrity failure: {name}; run prepare_m2_final.py again")
    return dict(receipt=receipt, merge=json.loads((folder / "merge.json").read_text(encoding="utf-8")),
                benchmark=json.loads((folder / "benchmark.json").read_text(encoding="utf-8")),
                versions=pd.read_csv(folder / "versions.csv.gz"), members=pd.read_csv(folder / "members.csv"),
                cohorts=pd.read_csv(folder / "cohorts.csv"), kinds=pd.read_csv(folder / "element_kinds.csv"))


def fmt(value):
    if value is None or (not isinstance(value, (str, list, dict)) and pd.isna(value)):
        return "Not measured"
    if isinstance(value, (int, float)):
        return f"{value:,.0f}" if float(value).is_integer() else f"{value:,.6f}"
    return str(value)


def table(caption, headers, rows):
    row = lambda values, tag: "".join(f"<{tag}>{escape(fmt(v))}</{tag}>" for v in values)
    display(HTML('<div class="m2-report-table-wrap"><table class="m2-report-table">'
                 f'<caption>{escape(caption)}</caption><thead><tr>{row(headers, "th")}</tr></thead><tbody>'
                 + "".join(f'<tr>{row(values, "td")}</tr>' for values in rows) + '</tbody></table></div>'))


def note(text):
    display(HTML(f'<div class="m2-report-notice" role="note">{escape(text)}</div>'))


def show(fig, title, x, y, **layout):
    options = dict(template="plotly_white", title=title, xaxis_title=x, yaxis_title=y,
                   height=430, font=dict(family="Arial, sans-serif", size=13),
                   margin=dict(l=70, r=25, t=75, b=100))
    options.update(layout)
    fig.update_layout(**options)
    fig.show(renderer="plotly_mimetype", config={"responsive": True, "displaylogo": False})


def paper_coverage(versions):
    frame = versions.assign(strict=versions.status.eq("strict_success"), body=versions.status.isin(STATES[:2]))
    papers = frame.groupby("arxiv_id").agg(versions=("version", "size"), strict=("strict", "sum"), body=("body", "sum"),
                                           max_version=("version", "max"), min_version=("version", "min"))
    return papers


def m2_results():
    d = load()
    v, cohorts, kinds, merge = d["versions"], d["cohorts"], d["kinds"], d["merge"]
    n, papers = len(v), paper_coverage(v)
    counts = v.status.value_counts().reindex(STATES, fill_value=0)
    note(f"Completed group export, created {merge['created_utc']}. Structural marker verified={merge['verified']}; dataset_ready={merge['dataset_ready']}. These flags describe different guarantees; semantic correctness is not certified by the merge.")
    table("Dataset scope and final table rows", ["Measure", "Value", "Unit / evidence"],
          [["Members", len(d["members"]), "source_members.json"], ["Cohorts", cohorts.cohort.nunique(), "unique cohorts, 1–200"],
           ["Publications", len(papers), "distinct arxiv_id"], ["Version records", n, "unique (arxiv_id, version)"],
           *[[name, rows, "final union table rows"] for name, rows in merge["tables"].items()]])
    table("Outcomes: denominator is every recorded version", ["Final outcome", "Versions", "Share (%)"],
          [[state, int(counts[state]), 100 * counts[state] / n] for state in STATES])
    strict, body = int(counts.iloc[0]), int(counts.iloc[:2].sum())
    note(f"Strict success = {strict:,}/{n:,} = {100*strict/n:.4f}%. Body-export coverage proxy = (strict + partial)/all versions = {body:,}/{n:,} = {100*body/n:.4f}%. The proxy includes partial outputs and is not a semantic accuracy score.")
    fig = go.Figure()
    names = list(d["members"].name)
    for state, color in zip(STATES, COLORS):
        values = [int(((v.member == name) & (v.status == state)).sum()) for name in names]
        fig.add_bar(name=state, x=names, y=values, marker_color=color,
                    hovertemplate="%{x}<br>%{y:,.0f} versions<extra>" + state + "</extra>")
    show(fig, "Version outcomes by member", "Member", "Recorded versions", barmode="stack", legend=dict(orientation="h", y=-.2))
    note("Source: projected version_results.csv; counts include every final outcome. Member workloads differ in version count and document complexity.")
    measures = [("All recorded versions strict", (papers.strict == papers.versions).sum()),
                ("At least one recorded version strict", (papers.strict > 0).sum()),
                ("All recorded versions export a body", (papers.body == papers.versions).sum()),
                ("At least one recorded version exports a body", (papers.body > 0).sum())]
    table("Publication-level coverage within the recorded version inventory", ["Condition", "Publications", "Share of publications (%)"],
          [[label, int(value), 100 * value / len(papers)] for label, value in measures])
    discontinuous = int(((papers.min_version != 1) | (papers.max_version != papers.versions)).sum())
    note(f"Observed version sequences: {discontinuous:,} publications have a gap or do not start at v1. This checks the supplied records only; it does not independently prove that no later arXiv version exists or reconcile a different M1 snapshot.")
    histogram = papers.versions.value_counts().sort_index()
    show(go.Figure(go.Bar(x=histogram.index, y=histogram.values, marker_color=COLORS[0])),
         "Recorded versions per publication", "Number of recorded versions", "Publications")
    if not kinds.empty:
        require_total = int(kinds["count"].sum())
        if require_total != merge["tables"]["elements"]:
            raise ValueError("Element-kind counts differ from the verified element table")
        table("Element kinds after normalization and union", ["Kind", "Elements", "Share (%)"],
              [[r.kind, int(r.count), 100 * r.count / require_total] for r in kinds.itertuples(index=False)])
        order = kinds.sort_values("count")
        show(go.Figure(go.Bar(x=order["count"], y=order.kind, orientation="h", marker_color=COLORS[0])),
             "Element-kind distribution", "Final elements", "Kind", height=520)
        note("Source: elements.parquet, projected kind column read in bounded Arrow batches; its entire file SHA-256 and row count were checked. Figure/table blocks use the figure kind; no separate table count is inferred. Recovery kinds are retained as exported.")
    else:
        note("Element-kind distribution was not measured: supply elements.parquet to the preparation step. No zero counts are substituted.")
    table("Deduplication evidence", ["Table", "Before union", "After union", "Reduction"],
          [[name, None, rows, "Not measured"] for name, rows in merge["tables"].items() if name in {"elements", "bibtex"}])
    note("No defensible before-deduplication counts are present in the measured benchmark. Hierarchy edges are version-specific structural links, not a validated pre-deduplication element counter; no reduction percentage is estimated.")
    cross = pd.crosstab(v.status, v.original_status).reindex(STATES, fill_value=0)
    table("Final outcome versus original native status", ["Final outcome", *list(cross.columns)],
          [[state, *[int(x) for x in cross.loc[state]]] for state in STATES])
    note("The final failed label can include source-unavailable or empty-no-TeX records. It must not be interpreted as a count of parser bugs. Partial results retain a separate quality contract and cannot be relabelled strict.")
    quality = v.quality.value_counts(dropna=False)
    table("Recorded quality labels (not accuracy measurements)", ["Source label", "Version records"], [[str(k), int(x)] for k, x in quality.items()])


def m2_benchmark():
    d = load()
    members, cohorts = d["members"], d["cohorts"]
    group, merge = d["benchmark"]["group"], d["merge"]
    wall = cohorts.wall_seconds.sum()
    active = cohorts.active_parsing_seconds.sum()
    rss = int(cohorts.peak_tree_rss_bytes.max())
    publications = int(cohorts.publications.sum())
    member_bytes = int(members.final_output_storage_bytes.sum())
    table("Group benchmark, recomputed from cohort/member records", ["Measure", "Value", "Unit / interpretation"],
          [["Summed cohort wall time", wall, "seconds; sum, not parallel elapsed time"],
           ["Mean measured wall time / publication", wall / publications, "seconds/publication"],
           ["Summed active-parsing wall time", active, "seconds; separately measured scope"],
           ["Maximum sampled process-tree RSS", rss, "bytes; maximum across cohorts"],
           ["Maximum sampled process-tree RSS", rss / 2**20, "MiB"],
           ["Four member exports, three tables each", member_bytes, "bytes; sum of member outputs"],
           ["Consolidated group, three tables", merge["consolidated_parquet_bytes"], "bytes; manifest-declared merged output size"]])
    records = list(members.itertuples(index=False))
    table("Per-member workload", ["Member", "Cohorts", "Publications", "Versions"],
          [[r.name, int(r.cohorts), int(r.publications), int(r.versions)] for r in records])
    table("Per-member time measurements", ["Member", "Wall (s)", "s/publication", "Active parsing (s)"],
          [[r.name, r.total_cohort_wall_seconds, r.total_cohort_wall_seconds / r.publications,
            r.active_parsing_wall_seconds_summed] for r in records])
    table("Per-member resource measurements", ["Member", "Peak RSS (MiB)", "Member output (MiB)"],
          [[r.name, r.peak_observed_process_tree_rss_bytes / 2**20, r.final_output_storage_bytes / 2**20] for r in records])
    note(f"Time is the sum of measured cohort invocations. Four people may run concurrently or resume across sessions; {wall:,.3f} seconds of summed work is not a measured elapsed duration for the whole team. Active time is a component with its own scope, not a substitute for end-to-end wall time.")
    show(go.Figure(go.Bar(x=members.name, y=members.total_cohort_wall_seconds / 3600, marker_color=COLORS[0],
                         customdata=members.versions, hovertemplate="%{x}<br>%{y:.3f} hours<br>%{customdata:,} versions<extra></extra>")),
         "Measured cohort wall time by member", "Member", "Sum of cohort wall time (hours)")
    show(go.Figure(go.Bar(x=members.name, y=members.peak_observed_process_tree_rss_bytes / 2**20, marker_color=COLORS[1])),
         "Largest sampled process-tree RSS by member", "Member", "RSS (MiB)")
    fig = go.Figure()
    for name in members.name:
        rows = cohorts[cohorts.member == name]
        fig.add_scatter(name=name, x=rows.cohort, y=rows.wall_seconds, mode="markers", customdata=rows.versions,
                        hovertemplate="Cohort %{x}<br>%{y:.3f} s<br>%{customdata:,} versions<extra>" + name + "</extra>")
    show(fig, "Cohort-level wall-time variation", "Cohort ID", "Measured end-to-end wall time (s)", legend=dict(orientation="h", y=-.2))
    note("These are workload comparisons, not a controlled speed ranking. Version counts, source structure, retries, recovery paths and runtime conditions can differ; this report does not attribute a causal performance advantage to a member.")
    table("Measurement limits", ["Topic", "What the evidence supports"],
          [["RSS", "100 ms samples of coordinator plus descendants; shared pages may be counted more than once; transient peaks can be missed."],
           ["Aggregation", "Take the maximum observed RSS; never add four independent run peaks."],
           ["Storage", "Member-export storage and consolidated-group storage refer to different physical files."],
           ["CPU-only Colab", "Not independently established by the supplied resource summaries; runtime/setup evidence is required."],
           ["Deduplication", "Before-union element and BibTeX counts were not independently measured."],
           ["Unmeasured resources", "Average RSS and peak disk usage are unavailable; neither is replaced with zero."]])
    note("Primary performance sources: benchmark_group10_m2.json, per_member_benchmark.csv, per_cohort_benchmark.csv and benchmark_limitations.md. The merge's benchmark_summary.json is used for counts/provenance, not as a replacement for the actual measurements.")
