"""M2 presentation from offline report artifacts; never run the parser."""
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_artifact(name, *, optional=False):
    path = ROOT / "data" / name
    if optional and not path.exists():
        return {"is_placeholder": True, "status": "unavailable"}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Artifact phải là JSON object: {name}")
    return value



def formatted(value):
    if value is None:
        return "Chưa có số đo"
    if isinstance(value, (int, float)):
        return f"{value:,.0f}".replace(",", ".") if float(value).is_integer() else f"{value:,.2f}"
    return str(value)



def table(caption, headers, rows):
    from IPython.display import HTML, display
    cells = lambda row, tag: "".join(f"<{tag}>{escape(formatted(x))}</{tag}>" for x in row)
    display(HTML('<div class="m2-report-table-wrap"><table class="m2-report-table">'
                 f'<caption>{escape(caption)}</caption><thead><tr>{cells(headers, "th")}</tr></thead>'
                 '<tbody>' + "".join(f'<tr>{cells(row, "td")}</tr>' for row in rows) + '</tbody></table></div>'))



def notice(message):
    from IPython.display import HTML, display
    display(HTML(f'<div class="m2-report-notice" role="note">{escape(message)}</div>'))



def m2_value(data, section, key):
    if data.get("is_placeholder", True):
        return None
    return data.get(section, {}).get(key)



def m2_results():
    data = read_artifact("m2_summary.json", optional=True)
    notice("M2 đang chạy trên Google Colab theo thông tin nhóm. Chưa có snapshot được xác nhận cho báo cáo." if data.get("is_placeholder", True)
           else f"Snapshot M2: {data.get('status', 'UNKNOWN')}. Đọc provenance, scope và định nghĩa mẫu số trước khi diễn giải.")
    specs = [("Publications đã xử lý", "total_publications_processed", "paper"),
             ("Versions đã xử lý", "total_versions_processed", "version"),
             ("Versions strict thành công", "successful_parsed_versions", "version"),
             ("Versions không có TeX", "empty_records_versions", "version"),
             ("Versions lỗi", "failed_parsing_versions", "version"),
             ("Tỷ lệ parsing (xem mẫu số snapshot)", "parsing_success_rate_percent", "%")]
    table("M2 · Kết quả chỉ xuất hiện khi có artifact đã xác nhận", ["Chỉ số", "Giá trị", "Đơn vị"],
          [(label, m2_value(data, "parsing_overview", key), unit) for label, key, unit in specs])
    for label, before_key, after_key in [("Elements", "elements_before_dedup", "elements_after_dedup"),
                                          ("BibTeX", "bibtex_entries_before_dedup", "bibtex_entries_after_dedup")]:
        before, after = [m2_value(data, "deduplication_metrics", key) for key in (before_key, after_key)]
        table(f"M2 · {label} trước/sau dedup", ["Trước", "Sau", "Phạm vi"], [[before, after, "Cùng tập publication/version đã được đối soát"]])
        if before is not None and after is not None:
            import plotly.graph_objects as go
            fig = go.Figure(go.Bar(x=["Trước dedup", "Sau dedup"], y=[before, after], marker_color=["#64748b", "#0e7490"]))
            fig.update_layout(template="plotly_white", title=f"M2 · {label}", yaxis_title="Số bản ghi", height=340)
            fig.show(renderer="plotly_mimetype", config={"responsive": True, "displaylogo": False})
    if not data.get("is_placeholder", True):
        for section, caption in [("hierarchy_distribution", "Phân bố hierarchy"), ("parse_errors_analysis", "Phân loại lỗi")]:
            values = data.get(section, {})
            table(caption, ["Chỉ số", "Giá trị"], [(key, json.dumps(val, ensure_ascii=False) if isinstance(val, dict) else val) for key, val in values.items()])



def m2_benchmark():
    data = read_artifact("m2_benchmark.json", optional=True)
    pending = data.get("is_placeholder", True)
    notice("Chưa có benchmark M2 đã xác nhận. Thông tin hardware trong artifact placeholder không được xem là cấu hình đo thực tế." if pending
           else f"Benchmark M2: {data.get('status', 'UNKNOWN')}; chỉ áp dụng cho phạm vi ghi trong provenance.")
    specs = [("time_metrics", "total_wall_time_seconds", "Wall đầu-cuối", "s"),
             ("time_metrics", "avg_time_per_publication_seconds", "Trung bình / publication", "s/paper"),
             ("time_metrics", "avg_time_per_version_seconds", "Trung bình / version", "s/version"),
             ("memory_metrics", "peak_ram_mb", "RAM đỉnh", "MB"),
             ("memory_metrics", "avg_ram_mb", "RAM trung bình", "MB"),
             ("storage_metrics", "peak_disk_usage_gb", "Disk đỉnh", "GB"),
             ("storage_metrics", "final_parquet_output_gb", "Ba bảng Parquet", "GB")]
    table("M2 · Phạm vi đo phải đi cùng mỗi chỉ số", ["Chỉ số", "Giá trị", "Đơn vị"],
          [(label, m2_value(data, section, key), unit) for section, key, label, unit in specs])
    if not pending:
        table("Môi trường do artifact khai báo", ["Thuộc tính", "Giá trị"], list(data.get("environment", {}).items()))
