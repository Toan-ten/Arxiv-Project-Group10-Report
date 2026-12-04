# Dữ liệu nguồn và hướng dẫn biên dịch tái lập

## Nguồn đầu vào chính thức của nhóm

Bộ dữ liệu cuối nằm trong [thư mục kết quả cuối của Nhóm 10](https://drive.google.com/drive/folders/1vVUHn52LH-GTjs_nr-P5vyKgGnDXkEsZ), tại `merged-m2-group10-full-cohorts-0001-0200/`:

- `GROUP_MERGE_COMPLETE.json`, `manifest.json`, `source_members.json`;
- `version_results.csv`, `version_results.json`;
- `benchmark_summary.json`, `benchmark_by_member.json`;
- `elements.parquet` phục vụ phân bố loại phần tử; có thể bổ sung `bibtex.parquet` và `hierarchy.parquet` cục bộ để kiểm tra checksum toàn tệp và số dòng;
- `member_manifests/` vẫn là bằng chứng nguồn gốc của bước hợp nhất; báo cáo không thay thế hoặc sửa đổi thư mục này.

[Thư mục benchmark thực tế](https://drive.google.com/drive/folders/1Aon9BATTTOSKaKxECLxxwyzPiZXMp9Tq) cung cấp `benchmark_group10_m2.json`, `per_member_benchmark.csv`, `per_cohort_benchmark.csv` và `benchmark_limitations.md`. Đây là nguồn đo chính cho thời gian/RSS/dung lượng, thay vì bản tổng hợp của bước hợp nhất vốn tập trung vào số đếm.

## Chuẩn bị đường dẫn cục bộ

Tải hoặc sao chép các tệp nguồn đã hoàn tất vào hai thư mục cục bộ không được Git theo dõi. Không trỏ script đến thư mục đang được một đợt chạy ghi dữ liệu. Không commit Parquet lớn, tệp nén và đường dẫn thô/riêng tư.

Khi đã có môi trường ảo của báo cáo và Node/npm, chạy từ thư mục gốc của kho báo cáo:

```powershell
$env:M2_MERGED_DIR = 'C:\path\to\merged-m2-group10-full-cohorts-0001-0200'
$env:M2_BENCHMARK_DIR = 'C:\path\to\actual-benchmark'
.venv\Scripts\python.exe scripts/prepare_m2_final.py
.venv\Scripts\python.exe scripts/validate_report.py
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe scripts/build_report.py --fresh
.venv\Scripts\python.exe scripts/preview_report.py --port 8000
```

Cũng có thể truyền trực tiếp `--merged-dir`, `--benchmark-dir` và `--output`. Đường dẫn nguồn là cấu hình, không gắn cứng thư mục cá nhân. Bước chuẩn bị dùng Python/PyArrow khai báo trong `report_book/requirements.txt`, kiểm tra SHA-256 theo luồng và chỉ đọc cột `kind` từ `elements.parquet` hiện có theo batch 65,536 dòng. Bước này không gọi crawler/parser hoặc tải dữ liệu.

## Gói đầu vào trích gọn có thể công khai

Bước chuẩn bị tạo `report_book/data/m2_final/` gồm:

- `merge.json`: phạm vi xác minh giới hạn, tổng số dòng các bảng, khoảng cohort, dung lượng và kết quả kiểm tra Parquet hiện có;
- `benchmark.json`, `members.csv`, `cohorts.csv`: số đo thực tế đã loại đường dẫn riêng tư;
- `versions.csv.gz`: dữ liệu trích về định danh/kết quả/chất lượng của từng phiên bản, không chứa đường dẫn;
- `element_kinds.csv`: số lượng từng loại phần tử tính theo batch;
- `receipt.json`: SHA-256 nguồn gốc, liên kết thư mục nguồn, mô tả phép biến đổi và checksum của gói trích gọn.

Biên nhận được kiểm tra trước khi biên dịch. Khi tạo lại, gói trích gọn hiện có được sao lưu tại `.report-build/final-input-backups/`, là thư mục bị Git bỏ qua. Thông báo lỗi thô, trường mã số sinh viên, đường dẫn Drive và dữ liệu khoa học dung lượng lớn không được chép vào gói báo cáo. Để build từ gói đã chuẩn bị khác, đặt `M2_REPORT_INPUTS` đến thư mục tương ứng; gói phải có biên nhận hợp lệ.

## Các phép kiểm tra và ý nghĩa

Bước chuẩn bị từ chối phiên bản trùng, khoảng cohort thiếu/chồng lấn, checksum giữa tệp đánh dấu và manifest không khớp, CSV/JSON không khớp, số đếm thành viên/cohort/nhóm không nhất quán, mẫu số tỷ lệ thành công sai và cách tổng hợp wall time/RSS/dung lượng không nhất quán. Parquet hiện có cục bộ được đối chiếu với dung lượng khai báo, SHA-256 toàn tệp và số dòng.

Quá trình biên dịch đọc gói trích gọn, tính tỷ lệ/độ bao phủ bài báo và sinh bảng cùng biểu đồ tương tác. Lỗi thực thi notebook không bị bỏ qua. Notebook M2 tắt cache thực thi; CI build từ thư mục đầu ra mới. Các hình thống kê không lấy từ output đã lưu hoặc ảnh chụp dán vào.

Script `import_m2_snapshot.py` trước đây hỗ trợ một snapshot benchmark lịch sử gồm bảy tệp với định dạng khác. Script này không được dùng để diễn giải lại định dạng kết quả cuối của nhóm. Số đếm trước deduplication và bằng chứng xác minh điều kiện chỉ dùng CPU vẫn chưa có; dữ liệu thiếu không bao giờ được đổi thành 0.

Xem thử: `http://127.0.0.1:8000/Arxiv-Project-Group10-Report/overview-1/`. Đầu ra build là `report_book/_build/html`; CI chỉ tải lên thư mục này. Mã nguồn báo cáo, bằng chứng chuẩn bị dữ liệu và đầu vào lớn bên ngoài có vai trò riêng.
