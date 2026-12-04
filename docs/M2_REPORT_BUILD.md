# Báo cáo M2 — build, PR và cập nhật snapshot

## Phạm vi bàn giao ngày 04/12/2026

Theo người dùng, hạn nộp là 24:00 ngày 04/12/2026 (Asia/Ho_Chi_Minh). Nhánh `docs/m2-report-20261204` tiếp tục từ commit `9748999`, được rebase lên `origin/main` tại `6b8609e` sau các PR M1 và poster của nhóm. Rebase đổi hash commit nền M2; không force-push hoặc thay lịch sử main.

Xung đột duy nhất là notebook thống kê M2: bản main chỉnh câu dẫn của skeleton, còn nhánh M2 thay skeleton bằng bảng đọc artifact. Giữ bản triển khai M2 và ý định bỏ cách diễn đạt bám đề. Các file M1, dữ liệu M1, trang chủ, phụ lục, tests M1 và poster không bị sửa so với main.

Lựa chọn `site.template: book-theme` giữ như main; CSS chỉ áp dụng class M2. Renderer này làm sơ đồ Mermaid mới bị trống trong kiểm tra browser, nên riêng sơ đồ kiến trúc M2 dùng SVG cục bộ, không thêm JavaScript hoặc thay theme M1. Đây là sơ đồ kiến trúc tĩnh, không phải kết quả thực nghiệm. Các bảng và biểu đồ thống kê vẫn được tính từ artifact trong lúc compilation.

## Build ngoại tuyến

Môi trường Windows đã kiểm tra: Python 3.14.1, Jupyter Book 2.1.7, Node 22.17.0, npm 10.9.2. Dependencies trực tiếp được ghim; dependencies gián tiếp chưa khóa toàn bộ. Không sửa Python toàn cục.

Node/npm cần trong PATH. Từ root, dùng interpreter của venv:

```powershell
& .\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
& .\.venv\Scripts\python.exe -X utf8 -B scripts/validate_report.py
& .\.venv\Scripts\python.exe -X utf8 -B -m pytest tests -q --basetemp=.report-build/pytest-local
& .\.venv\Scripts\python.exe -m pip check
& .\.venv\Scripts\python.exe -X utf8 -B scripts/build_report.py --fresh
& .\.venv\Scripts\python.exe -B scripts/preview_report.py --port 8000
```

`--fresh` giữ output cũ trong `.report-build/<UTC timestamp>/previous-build`, không xóa. Lệnh con thực tế: `python -m jupyter_book build --html --execute --strict --ci --execute-parallel 1`. Kernel sử dụng đúng interpreter, runtime riêng và backend matplotlib_inline. Hai notebook M2 đặt `execute.cache: false`; đổi snapshot cũng phải thực thi lại.

Output: `report_book/_build/html`. Preview: `http://127.0.0.1:8000/Arxiv-Project-Group10-Report/overview-1/`. Statistics ở `statistics-1/`, benchmark ở `benchmark-1/`; route M2 cũ `index-2/` chuyển về overview. Đợi static export kết thúc trước khi kiểm assets.

Build không tải corpus, không gọi API lấy kết quả, không chạy parser/crawler và không đọc campaign đang ghi. Theme/npm có thể cần mạng. Logs đã che token Jupyter, command, input checksums và exit status nằm trong `.report-build/`, không đưa vào Git/website.

## Quy trình nhận snapshot thật

Gửi nguyên một snapshot bất biến đã READY từ `reports/aggregate_0001-0200/snapshot-*/`, hoặc snapshot batch/partial có scope rõ. Cần đúng bảy file:

1. `benchmark_summary.json`
2. `benchmark_summary.csv`
3. `paper_results.csv`
4. `m2_errors.csv`
5. `error_statistics.csv`
6. `report_checksums.json`
7. `READY.json`

Không dùng LATEST một mình, `.building-*`, folder ghi dở hoặc cộng các batch chồng lấn. Hợp đồng chi tiết: `report_book/m2/data-contract.md`.

```text
python scripts/import_m2_snapshot.py <closed-snapshot>
python scripts/import_m2_snapshot.py <closed-snapshot> --apply
python scripts/validate_report.py
python -m pytest tests -q
python scripts/build_report.py --fresh
```

Lệnh đầu chỉ kiểm; `--apply` cập nhật đúng `report_book/data/m2_summary.json`, `m2_benchmark.json`, `m2_snapshot_receipt.json`, sao lưu input cũ vào `.report-build/m2-imports/`. Nó kiểm READY/checksum, CSV/JSON, scope, version trùng, audit và mẫu số, không tự thay schema pipeline. Receipt giúp CI từ chối cặp input lệch snapshot hoặc bị sửa dở.

Importer chỉ xuất số tổng hợp và provenance cần thiết, không công khai raw error messages/paths riêng. Integrity của gói không thay full native audit. Các artifact M2 hiện vẫn placeholder; không áp dụng fixture vào report. Chỉ commit ba artifact mới sau khi review scope/provenance, rồi push nhánh M2 để PR build lại. Bảng, outcome chart và chart dedup có đủ evidence sẽ tự cập nhật; không cần viết lại notebook.

Các chỉ số chưa có evidence vẫn null: BibTeX trước union kể cả recovery; độ sâu/kind hierarchy; RAM toàn cây tiến trình, disk peak/final size và wall đầu-cuối. Không dùng active time thay wall; không coi CPU-parent peak RSS là RAM toàn hệ thống. Shard Parquet và native evidence cần cho phân tích bổ sung được ghi chính xác trong hợp đồng dữ liệu.

## CI và điều kiện trước merge

Workflow chạy khi PR vào main, thực thi tests/validator và clean build, chỉ upload thư mục HTML. Deploy job chỉ chạy khi ref là main. Không dùng pull_request_target và không cấp quyền ghi Pages cho build PR.

Đã đọc GitHub API: Pages `build_type=workflow`, HTTPS và URL public đúng; environment github-pages chỉ cho nhánh main deploy. API branch protection trả `Branch not protected`; do đó phải tự kiểm PR mergeable, head SHA mới nhất và build success trước khi merge. Không sửa hosting/protection hoặc tự merge trong tác vụ này.

## Kiểm chứng local

- `python -m pytest tests -q --basetemp=.report-build/pytest-m2-pr-svg`: 17 passed, gồm tests M1 giữ nguyên và kiểm receipt, checksum, verified denominator, dữ liệu thiếu, fixture chart và PR deployment gate.
- `python scripts/validate_report.py`: 17 trang TOC, 35 notebook code cells, 15 local links, input M2 pending; cấu hình/assets/kernelspec hợp lệ.
- `python -m pip check`: No broken requirements found.
- Build cuối `.report-build/20261204T133414142146Z/build.json` đã exit 0: 6 notebook, 35 cells, 32 bảng, 8 PNG trên toàn Book, riêng M2 4 bảng; 539 HTML links/assets hợp lệ. Có cảnh báo metadata theme `extra key ignored: multiple`, không làm strict build thất bại.
- Chromium trên theme như main xác nhận bảng M2, mobile menu, width 390/390 px, dark colors và route cũ; không có page errors. Sơ đồ Mermaid trống đã được thay bằng SVG chỉ ở M2; browser check cuối yêu cầu ảnh tải thành công. Evidence: `.report-build/browser-m2-results.json` và `.report-build/screenshots-m2/`.
- `git diff --exit-code origin/main -- report_book/m1 report_book/data/m1* report_book/index.md report_book/appendix.md tests/test_m1_report_data.py poster`: exit 0.

M2 chưa có snapshot thật thì đây là nền report sẵn nhận dữ liệu, không phải nghiệm thu toàn bộ kết quả M2. Trạng thái CI/PR cuối được ghi ở PR và báo cáo bàn giao.
