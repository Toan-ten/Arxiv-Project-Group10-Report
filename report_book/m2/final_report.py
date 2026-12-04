"""Phân tích M2 bằng tiếng Việt từ gói đầu vào ngoại tuyến trích gọn đã xác minh."""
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
            raise ValueError(f"Đầu vào M2 không toàn vẹn: {name}; chạy lại prepare_m2_final.py")
    return dict(receipt=receipt, merge=json.loads((folder / "merge.json").read_text(encoding="utf-8")),
                benchmark=json.loads((folder / "benchmark.json").read_text(encoding="utf-8")),
                versions=pd.read_csv(folder / "versions.csv.gz"), members=pd.read_csv(folder / "members.csv"),
                cohorts=pd.read_csv(folder / "cohorts.csv"), kinds=pd.read_csv(folder / "element_kinds.csv"))


def fmt(value):
    if value is None or (not isinstance(value, (str, list, dict)) and pd.isna(value)):
        return "Chưa đo"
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
    note(f"Bộ dữ liệu cuối của nhóm, tạo lúc {merge['created_utc']}. Cờ xác minh cấu trúc verified={merge['verified']}; dataset_ready={merge['dataset_ready']}. Hai cờ có phạm vi bảo đảm khác nhau; bước hợp nhất không chứng nhận độ đúng ngữ nghĩa.")
    table("Phạm vi dữ liệu và số dòng các bảng cuối", ["Đại lượng", "Giá trị", "Đơn vị / bằng chứng"],
          [["Thành viên", len(d["members"]), "source_members.json"], ["Cohort (lô)", cohorts.cohort.nunique(), "cohort duy nhất, 1–200"],
           ["Bài báo", len(papers), "arxiv_id phân biệt"], ["Bản ghi phiên bản", n, "cặp (arxiv_id, version) duy nhất"],
           *[[name, rows, "số dòng bảng cuối sau hợp nhất"] for name, rows in merge["tables"].items()]])
    table("Kết quả: mẫu số là toàn bộ phiên bản được ghi nhận", ["Kết quả cuối", "Số phiên bản", "Tỷ lệ (%)"],
          [[state, int(counts[state]), 100 * counts[state] / n] for state in STATES])
    strict, body = int(counts.iloc[0]), int(counts.iloc[:2].sum())
    note(f"Strict success (thành công theo điều kiện nghiêm ngặt) = {strict:,}/{n:,} = {100*strict/n:.4f}%. Chỉ báo độ bao phủ xuất nội dung chính = (strict + partial)/toàn bộ phiên bản = {body:,}/{n:,} = {100*body/n:.4f}%. Chỉ báo này bao gồm đầu ra partial success (thành công một phần), không phải điểm độ chính xác ngữ nghĩa.")
    fig = go.Figure()
    names = list(d["members"].name)
    for state, color in zip(STATES, COLORS):
        values = [int(((v.member == name) & (v.status == state)).sum()) for name in names]
        fig.add_bar(name=state, x=names, y=values, marker_color=color,
                    hovertemplate="%{x}<br>%{y:,.0f} phiên bản<extra>" + state + "</extra>")
    show(fig, "Kết quả phiên bản theo thành viên", "Thành viên", "Số phiên bản được ghi nhận", barmode="stack", legend=dict(orientation="h", y=-.2))
    note("Nguồn: dữ liệu trích từ version_results.csv; số đếm bao gồm mọi kết quả cuối. Khối lượng công việc của các thành viên khác nhau về số phiên bản và độ phức tạp tài liệu.")
    measures = [("Mọi phiên bản được ghi nhận đều đạt strict", (papers.strict == papers.versions).sum()),
                ("Ít nhất một phiên bản được ghi nhận đạt strict", (papers.strict > 0).sum()),
                ("Mọi phiên bản được ghi nhận đều xuất được nội dung chính", (papers.body == papers.versions).sum()),
                ("Ít nhất một phiên bản được ghi nhận xuất được nội dung chính", (papers.body > 0).sum())]
    table("Độ bao phủ bài báo trong danh mục phiên bản được ghi nhận", ["Điều kiện", "Số bài báo", "Tỷ lệ bài báo (%)"],
          [[label, int(value), 100 * value / len(papers)] for label, value in measures])
    discontinuous = int(((papers.min_version != 1) | (papers.max_version != papers.versions)).sum())
    note(f"Chuỗi phiên bản quan sát được: {discontinuous:,} bài báo có khoảng trống hoặc không bắt đầu từ v1. Kiểm tra này chỉ xét các bản ghi được cung cấp; không chứng minh độc lập rằng arXiv không có phiên bản mới hơn và không đối soát lại snapshot M1 khác.")
    histogram = papers.versions.value_counts().sort_index()
    show(go.Figure(go.Bar(x=histogram.index, y=histogram.values, marker_color=COLORS[0])),
         "Số phiên bản được ghi nhận trên mỗi bài báo", "Số phiên bản được ghi nhận", "Số bài báo")
    if not kinds.empty:
        require_total = int(kinds["count"].sum())
        if require_total != merge["tables"]["elements"]:
            raise ValueError("Số đếm theo loại phần tử không khớp bảng phần tử đã xác minh")
        table("Loại phần tử sau chuẩn hóa và hợp nhất", ["Loại phần tử", "Số phần tử", "Tỷ lệ (%)"],
              [[r.kind, int(r.count), 100 * r.count / require_total] for r in kinds.itertuples(index=False)])
        order = kinds.sort_values("count")
        show(go.Figure(go.Bar(x=order["count"], y=order.kind, orientation="h", marker_color=COLORS[0])),
             "Phân bố loại phần tử", "Số phần tử cuối", "Loại phần tử", height=520)
        note("Nguồn: cột kind của elements.parquet được đọc theo Arrow batch có giới hạn; SHA-256 toàn tệp và số dòng đã được kiểm tra. Khối hình/bảng dùng loại figure; không suy ra số bảng riêng. Các loại phần tử từ phục hồi được giữ nguyên như đầu ra.")
    else:
        note("Chưa đo phân bố loại phần tử: cần cung cấp elements.parquet cho bước chuẩn bị. Không thay số liệu thiếu bằng 0.")
    table("Bằng chứng về deduplication (khử trùng lặp)", ["Bảng", "Trước hợp nhất", "Sau hợp nhất", "Mức giảm"],
          [[name, None, rows, "Chưa đo"] for name, rows in merge["tables"].items() if name in {"elements", "bibtex"}])
    note("Benchmark thực tế chưa có số đếm trước deduplication đủ căn cứ. Các cạnh hierarchy là liên kết cấu trúc riêng cho từng phiên bản, không phải bộ đếm phần tử trước deduplication đã được xác minh; báo cáo không ước lượng tỷ lệ giảm.")
    cross = pd.crosstab(v.status, v.original_status).reindex(STATES, fill_value=0)
    table("Đối chiếu kết quả cuối với trạng thái gốc của parser", ["Kết quả cuối", *list(cross.columns)],
          [[state, *[int(x) for x in cross.loc[state]]] for state in STATES])
    note("Nhãn failed cuối có thể bao gồm bản ghi không có nguồn hoặc không có TeX. Không được hiểu đây là số lỗi của parser. Kết quả partial giữ hợp đồng chất lượng riêng và không được đổi nhãn thành strict.")
    quality = v.quality.value_counts(dropna=False)
    table("Nhãn chất lượng được ghi nhận (không phải số đo độ chính xác)", ["Nhãn từ nguồn", "Số bản ghi phiên bản"], [[str(k), int(x)] for k, x in quality.items()])


def m2_benchmark():
    d = load()
    members, cohorts = d["members"], d["cohorts"]
    group, merge = d["benchmark"]["group"], d["merge"]
    wall = cohorts.wall_seconds.sum()
    active = cohorts.active_parsing_seconds.sum()
    rss = int(cohorts.peak_tree_rss_bytes.max())
    publications = int(cohorts.publications.sum())
    member_bytes = int(members.final_output_storage_bytes.sum())
    table("Benchmark nhóm, tính lại từ bản ghi cohort/thành viên", ["Đại lượng", "Giá trị", "Đơn vị / diễn giải"],
          [["Tổng wall time các cohort", wall, "giây; thời gian cộng dồn, không phải thời gian chạy song song"],
           ["Wall time đo trung bình / bài báo", wall / publications, "giây/bài báo"],
           ["Tổng wall time phân tích chủ động", active, "giây; phạm vi được đo riêng"],
           ["RSS cây tiến trình lớn nhất lấy mẫu được", rss, "bytes; giá trị lớn nhất giữa các cohort"],
           ["RSS cây tiến trình lớn nhất lấy mẫu được", rss / 2**20, "MiB"],
           ["Đầu ra bốn thành viên, mỗi người ba bảng", member_bytes, "bytes; tổng đầu ra các thành viên"],
           ["Ba bảng hợp nhất toàn nhóm", merge["consolidated_parquet_bytes"], "bytes; dung lượng đầu ra hợp nhất khai báo trong manifest"]])
    records = list(members.itertuples(index=False))
    table("Khối lượng công việc theo thành viên", ["Thành viên", "Số cohort", "Số bài báo", "Số phiên bản"],
          [[r.name, int(r.cohorts), int(r.publications), int(r.versions)] for r in records])
    table("Số đo thời gian theo thành viên", ["Thành viên", "Wall time (s)", "Giây/bài báo", "Phân tích chủ động (s)"],
          [[r.name, r.total_cohort_wall_seconds, r.total_cohort_wall_seconds / r.publications,
            r.active_parsing_wall_seconds_summed] for r in records])
    table("Số đo tài nguyên theo thành viên", ["Thành viên", "RSS cực đại (MiB)", "Đầu ra thành viên (MiB)"],
          [[r.name, r.peak_observed_process_tree_rss_bytes / 2**20, r.final_output_storage_bytes / 2**20] for r in records])
    note(f"Thời gian là tổng các lần chạy cohort đã đo. Bốn người có thể chạy đồng thời hoặc tiếp tục qua nhiều phiên; {wall:,.3f} giây công việc cộng dồn không phải thời gian thực trôi qua đã đo cho toàn nhóm. Thời gian phân tích chủ động là một thành phần có phạm vi riêng, không thay thế wall time từ đầu đến cuối.")
    show(go.Figure(go.Bar(x=members.name, y=members.total_cohort_wall_seconds / 3600, marker_color=COLORS[0],
                         customdata=members.versions, hovertemplate="%{x}<br>%{y:.3f} giờ<br>%{customdata:,} phiên bản<extra></extra>")),
         "Wall time các cohort theo thành viên", "Thành viên", "Tổng wall time các cohort (giờ)")
    show(go.Figure(go.Bar(x=members.name, y=members.peak_observed_process_tree_rss_bytes / 2**20, marker_color=COLORS[1])),
         "RSS cây tiến trình lớn nhất theo thành viên", "Thành viên", "RSS (MiB)")
    fig = go.Figure()
    for name in members.name:
        rows = cohorts[cohorts.member == name]
        fig.add_scatter(name=name, x=rows.cohort, y=rows.wall_seconds, mode="markers", customdata=rows.versions,
                        hovertemplate="Cohort %{x}<br>%{y:.3f} s<br>%{customdata:,} phiên bản<extra>" + name + "</extra>")
    show(fig, "Biến thiên wall time theo cohort", "Mã cohort", "Wall time đo từ đầu đến cuối (s)", legend=dict(orientation="h", y=-.2))
    note("Đây là so sánh khối lượng công việc, không phải xếp hạng tốc độ trong điều kiện kiểm soát. Số phiên bản, cấu trúc nguồn, lần thử lại, nhánh phục hồi và điều kiện môi trường chạy có thể khác nhau; báo cáo không quy lợi thế hiệu năng của một thành viên cho một nguyên nhân cụ thể.")
    table("Giới hạn phép đo", ["Chủ đề", "Phạm vi bằng chứng hỗ trợ"],
          [["RSS", "Lấy mẫu mỗi 100 ms trên tiến trình điều phối và tiến trình con; trang dùng chung có thể bị tính nhiều lần; có thể bỏ sót đỉnh ngắn."],
           ["Tổng hợp", "Lấy RSS lớn nhất quan sát được; không cộng đỉnh của bốn lần chạy độc lập."],
           ["Dung lượng", "Dung lượng đầu ra thành viên và dữ liệu hợp nhất toàn nhóm thuộc các tệp vật lý khác nhau."],
           ["Colab chỉ dùng CPU", "Chưa được xác nhận độc lập từ bản tổng hợp tài nguyên đã cung cấp; cần bằng chứng môi trường/cấu hình chạy."],
           ["Deduplication", "Số phần tử và mục BibTeX trước hợp nhất chưa được đo độc lập."],
           ["Tài nguyên chưa đo", "Chưa có RSS trung bình và dung lượng đĩa cực đại; không thay giá trị thiếu bằng 0."]])
    note("Nguồn hiệu năng chính: benchmark_group10_m2.json, per_member_benchmark.csv, per_cohort_benchmark.csv và benchmark_limitations.md. Tệp benchmark_summary.json của bước hợp nhất phục vụ số đếm/nguồn gốc, không thay thế các phép đo thực tế.")
