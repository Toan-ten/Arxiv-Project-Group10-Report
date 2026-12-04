# Báo cáo M2 — build và tiếp nhận kết quả

## Phạm vi

Nhánh `docs/m2-report-20261204` lấy nền từ `origin/main` tại `35be626` sau khi đồng đội merge M1 (`0287b8e`). Toàn bộ chỉnh sửa M1/trang chủ trước đó của Codex đã được bỏ khỏi working tree. Bản sao công việc cũ chỉ giữ trong `.report-build/scope-m2-20261204T104427Z`, không đưa vào commit hoặc artifact website.

Không sửa `report_book/m1`, dữ liệu M1, trang chủ, phụ lục hoặc tests M1. Thay đổi chung gồm dependencies, renderer theme, navigation M2 và build/workflow để notebook M2 thực thi khi compilation. Không sửa repository mã nguồn, chạy campaign, push hoặc deploy.

## Môi trường local đã kiểm tra

Windows PowerShell; Python 3.14.1, Jupyter Book 2.1.7, Node 22.17.0, npm 10.9.2. Dependencies trực tiếp ghim trong `report_book/requirements.txt`; packages chỉ cài trong `.venv` của report. Dependencies gián tiếp chưa khóa toàn bộ; CI Linux chưa chạy từ xa trong tác vụ này.

Renderer book-theme 1.4.1 ghim SHA `23f2df5493e23dfb1d9433c8aa64c87beb4232a3`: đã kiểm tra hiển thị rich outputs với MyST đi kèm Book 2.1.7. Theme mới hơn gây cảnh báo schema trên engine này. Backend Matplotlib inline bảo đảm rich figures được xuất khi thực thi notebook; không dùng backend Agg đơn thuần.

## Lệnh tại root

Node/npm cần sẵn trong PATH. Có thể gọi interpreter trực tiếp, không cần sửa execution policy Windows:

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -X utf8 -B scripts/validate_report.py
& .\.venv\Scripts\python.exe -X utf8 -B -m pytest tests -q --basetemp=.report-build/pytest-local
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -X utf8 -B scripts/build_report.py --fresh
& .\.venv\Scripts\python.exe -B scripts/preview_report.py --port 8000
```

`--fresh` chuyển output cũ vào `.report-build/<timestamp>/previous-build`, không xóa. Lệnh thực thi là `python -m jupyter_book build --html --execute --strict --ci --execute-parallel 1`. Kernel dùng đúng interpreter; runtime Jupyter riêng; đường dẫn dữ liệu tương đối. Hai trang tính toán M2 có `execute.cache: false` để thay snapshot cũng phải thực thi lại.

Output: `report_book/_build/html`; preview: `http://127.0.0.1:8000/Arxiv-Project-Group10-Report/`. M2 overview ở `overview-1/`, statistics ở `statistics-1/`, benchmark ở `benchmark-1/`. Route M2 cũ `index-2/` chuyển đến overview. Root public URL giữ nguyên.

Script giữ log đã che token Jupyter, command, checksum đầu vào, exit code và kết quả kiểm execution/HTML trong `.report-build/<timestamp>`. Cần đợi static export hoàn tất trước khi xem HTML; đường dẫn asset tạm chỉ được thay ở cuối bước export. Workflow chỉ upload thư mục HTML, không upload log hoặc tài liệu root.

## Dữ liệu M2

`m2_summary.json` và `m2_benchmark.json` vẫn là placeholder. File thiếu hiển thị chờ, JSON hỏng báo lỗi, `null` không đổi thành 0, hardware mẫu không được trình bày như số đo thực. Khi có snapshot đã chốt, đối soát provenance, phạm vi strict/partial/no-TeX và mẫu số trước khi cập nhật artifact. Xem `report_book/m2/data-contract.md`.

Notebook chỉ đọc artifact report ngoại tuyến. Build có thể tải theme/npm dependencies, nhưng không tải corpus hoặc gọi API lấy kết quả. Chưa có dữ liệu M2 thật thì bản này là nền báo cáo, không phải nghiệm thu kết quả M2.

## Kết quả thực chạy ngày 04/12/2026

Các lệnh Python dưới đây dùng `.venv\Scripts\python.exe -X utf8 -B` ở root; browser check dùng Python có Playwright sẵn trên máy, không thêm Playwright vào dependencies CI.

| Lệnh | Kết quả |
| :--- | :--- |
| `-m pytest tests -q --basetemp=.report-build/pytest-m2-final-b` | 9 passed: 5 tests M1 giữ nguyên từ main và 4 tests M2 |
| `scripts/validate_report.py` | PASS: 17 trang TOC, 33 code cells notebook, 14 local links; cấu hình/assets/kernelspec hợp lệ |
| `-m pip check` | `No broken requirements found` |
| `scripts/build_report.py --fresh` | Exit 0; 6 notebook thực thi, gồm cả 2 M2; 33 cells, 31 bảng, 8 PNG trên toàn Book; riêng M2 có 4 bảng sinh mới |
| `scripts/verify_build.py` | PASS: 623 liên kết/assets HTML; đủ execution evidence của 2 notebook M2; không có cell lỗi |
| `python -X utf8 -B .report-build/browser_m2_review.py` | PASS Chromium: overview/Mermaid, 3 bảng thống kê + 1 bảng benchmark, trạng thái pending, dark colors, menu mobile, route cũ; không có page errors |
| `git diff --exit-code origin/main -- report_book/m1 report_book/data report_book/index.md report_book/appendix.md tests/test_m1_report_data.py` | Exit 0: không đổi nội dung M1/trang chủ/artifacts/tests M1 |
| `git diff --check` | Không có lỗi whitespace; Git báo LF sẽ chuyển thành CRLF với workflow theo cấu hình checkout hiện có |

Build evidence: `.report-build/20261204T104618465654Z/build.json` và `build.log`. Cả hai notebook M2 ghi `[cache ignored]`; các notebook M1 chạy từ cache trống của clean build. Không thay notebook outputs đã commit của M1.

Browser evidence: `.report-build/browser-m2-results.json`; ảnh trong `.report-build/screenshots-m2/` gồm `m2-overview.png`, `m2-statistics.png`, `m2-benchmark.png`, `m2-statistics-dark.png`, `m2-mobile.png`. Viewport mobile 390 px có document width 390 px; bấm menu đi đến `statistics-1/` đúng base URL. Đã mở ảnh overview, statistics và mobile để kiểm tra trực quan.

Lần kiểm browser đầu gặp timeout do test chưa chấp nhận slash cuối route; lần kế tiếp phát hiện server preview trả redirect `/statistics-1/` làm mất project base và dẫn đến 404. Đã sửa `preview_report.py` giữ base trong `Location`, khởi động lại server và chạy lại toàn bộ browser check thành công. Lỗi này được xác định ở preview local; chưa suy ra lỗi tương tự trên GitHub Pages.

Không có Plotly thực nghiệm M2 trong HTML vì đầu vào còn placeholder; không dựng chart từ số giả. Hover/zoom M2 với dữ liệu thật và CI/deployment từ xa chưa được xác nhận. Git source repository kiểm tra lại vẫn sạch; không chạy crawler/parser hoặc đọc campaign đang ghi.
