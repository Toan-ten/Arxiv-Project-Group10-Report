# Phụ lục kỹ thuật và hướng dẫn tái lập

## 1. Hướng dẫn chạy quy trình thu thập M1 trên Google Colab

Quy trình thu thập dữ liệu Giai đoạn 1 vận hành trên máy ảo Google Colab ở chế độ **CPU-only** theo quy định môi trường chuẩn của đề bài, sử dụng sổ tay chính thức `notebooks/m1_pipeline_thu_thap_va_kiem_toan.ipynb` (commit ghim sổ tay `014ea31`, `main` chốt ngày 02/12/2026 tại `09ef066`).

Các bước thực hiện trên Colab:

1. **Chọn runtime CPU:** Vào trình đơn *Thời gian chạy* $\rightarrow$ *Đổi loại thời gian chạy* $\rightarrow$ chọn **CPU** (Python 3.11/3.12). Ô cấu hình từ chối chạy nếu phát hiện `COLAB_GPU=1` hoặc `COLAB_TPU_ADDR`.
2. **Khai báo Colab Secrets bắt buộc:** Thêm hai khóa `KAGGLE_API_TOKEN` và `SEMANTIC_SCHOLAR_API_KEY` trong mục *Secrets* của Colab và cấp quyền truy cập cho sổ tay (tuyệt đối không in hoặc ghi khóa ra mã nguồn, log hay điểm khôi phục).
3. **Ô 1 — Cấu hình Colab, gắn Drive và ghim SHA runtime:**
   Gắn Google Drive tại `/content/drive`, nhân bản kho mã nguồn, chuyển tới đúng mã SHA thực thi `M1_RUNTIME_COMMIT = "54e13ad6ef806546e8c720341c5d502f3f306f35"`, cài đặt `requirements.txt` và nạp dải ID tất định của thành viên qua `build_member_selection()` từ `config/group10_id_ranges.json` (đặt `COHORT_LIMIT = None` để chạy đủ 5.000 vị trí ID, hoặc `COHORT_LIMIT = 1` cho chạy thử 1 lô 100 ID ở thư mục riêng):
   ```python
   from src.m1_workflow import build_member_selection

   SELECTION = build_member_selection(MSSV, COHORT_LIMIT)
   ```
4. **Ô 2 — Pha thu thập arXiv (`run_m1_arxiv_member`):**
   Chuẩn bị/xác minh snapshot & index Kaggle, xác nhận danh sách bài và phiên bản qua Atom API (lô $\le 20$ ID) và tải mã nguồn từng phiên bản `/src/{id}vN` với `auto_resume_429=True`:
   ```python
   from src.m1_workflow import run_m1_arxiv_member

   ARXIV_RESULT = run_m1_arxiv_member(
       MSSV,
       drive_root=DRIVE_ROOT,
       local_root=LOCAL_ROOT,
       cohort_limit=COHORT_LIMIT,
       kaggle_token=KAGGLE_API_TOKEN,
       auto_resume_429=True,
       auto_resume_429_max_per_cohort=1,
       auto_resume_429_max_per_session=2,
       auto_resume_429_cooldown_min_seconds=300,
       auto_resume_429_cooldown_max_seconds=600,
   )
   ```
5. **Ô 3 — Pha thu thập Semantic Scholar (`run_m1_s2_member`):**
   Chạy chiến lược `reference_strategy="batch_m1"` (lô tối đa 100 ID kết hợp fallback phân trang) kèm tự tiếp tục có giới hạn sau HTTP 429:
   ```python
   from src.m1_workflow import run_m1_s2_member

   S2_RESULT = run_m1_s2_member(
       MSSV,
       drive_root=DRIVE_ROOT,
       local_root=LOCAL_ROOT,
       semantic_scholar_api_key=S2_API_KEY,
       cohort_limit=COHORT_LIMIT,
       reference_strategy="batch_m1",
       auto_resume_429=True,
       auto_resume_429_max_per_cohort=1,
       auto_resume_429_max_per_session=2,
       auto_resume_429_cooldown_min_seconds=300,
       auto_resume_429_cooldown_max_seconds=600,
   )
   ```
6. **Ô 4 — Kiểm định, chuẩn hóa bảng làm việc và xuất chính thức:**
   Sau hai pha thu thập, gọi riêng `run_m1_validation_member()` (`m1-validation-v2`). Khi `VALIDATION_RESULT["status"] == "completed"`, gọi `run_m1_normalization_member()` (`m1-tables-v3`) để tạo bảng làm việc tại `exports/<fingerprint>/working/`. Chỉ bật `RUN_OFFICIAL_EXPORT = True` để gọi `run_m1_official_export_member()` khi toàn bộ kiểm tra chặn (`_official_blockers`) đã sạch:
   ```python
   from src.m1_workflow import (
       run_m1_validation_member,
       run_m1_normalization_member,
       run_m1_official_export_member,
   )

   VALIDATION_RESULT = run_m1_validation_member(
       MSSV, drive_root=DRIVE_ROOT, local_root=LOCAL_ROOT, cohort_limit=COHORT_LIMIT,
   )
   if VALIDATION_RESULT.get("status") == "completed":
       WORKING_RESULT = run_m1_normalization_member(
           MSSV, drive_root=DRIVE_ROOT, local_root=LOCAL_ROOT, cohort_limit=COHORT_LIMIT,
       )
   ```
   Khi phiên Colab bị ngắt, người vận hành chỉ cần xác nhận không còn tiến trình nào khác ghi trên cùng phạm vi, rồi chạy lại ô tương ứng với cùng cấu hình thành viên, `COHORT_LIMIT` và `DRIVE_ROOT`.

## 2. Tổng hợp ngoại tuyến và nạp dữ liệu vào kho báo cáo

Báo cáo Jupyter Book không tự thực hiện crawl qua mạng. Sau khi thu thập bằng chứng chính thức (`official/` và `evidence/`) của các thành viên về máy cục bộ, nhóm sử dụng bộ công cụ ngoại tuyến trong kho mã để kiểm chứng và kết xuất dữ liệu cho báo cáo:
- `scripts/verify_m1_group_tables.py`: Kiểm tra đồng bộ runtime, schema Arrow, checksum shard và tính không giao nhau giữa 4 bộ bảng `official/` của nhóm.
- `scripts/m1_group_statistics.py`: Tính toán thống kê nhóm và từng thành viên từ `official/` và báo cáo validation, xuất ra `m1_summary.json`, `m1_member_table.csv` và `m1_distributions.csv`.
- `scripts/m1_group_benchmark.py`: Tổng hợp bằng chứng phiên, thời gian chờ, RAM và dung lượng đĩa từ `evidence/<MSSV>/{reports,logs}`, xuất ra `m1_benchmark.json` và `m1_benchmark_sessions.csv`.

Các tệp số liệu trong thư mục `report_book/data/`:
- `m1_summary.json`, `m1_member_table.csv`, `m1_distributions.csv`: Số liệu thống kê M1 theo từng thành viên và tổng hợp nhóm.
- `m1_benchmark.json`, `m1_benchmark_sessions.csv`: Số liệu đo hiệu năng theo từng phiên, pha, thành viên và nhóm (`m1-group-benchmark-v1`).
- `m1_parameters.csv`: Bảng tham số và cơ chế vận hành M1 (đối chiếu runtime chốt `54e13ad`).
- `m2_summary.json`, `m2_benchmark.json`: Số liệu thống kê và hiệu năng của Giai đoạn 2.

Sau khi cập nhật dữ liệu trong `report_book/data/`, thực thi lại các sổ tay phân tích để lưu output và biên dịch sách:
```bash
cd Arxiv-Project-Group10-Report/report_book
JB_ALLOW_NODEENV=no python -m jupyter_book build --html --strict --ci
```

## 3. Cấu hình môi trường chuẩn

Bảng dưới đây phân tách môi trường thực thi mã nguồn M1 (Colab / CI mã nguồn) và môi trường biên dịch Jupyter Book (GitHub Actions CI):

| **Công cụ hoặc thư viện** | **Phiên bản / Cấu hình** | **Ghi chú** |
| :--- | :--- | :--- |
| Máy ảo Google Colab (M1) | Ubuntu 22.04 LTS, CPU-only | 2 vCPU, 12,67 GB RAM, 107,72 GB đĩa |
| Python (Mã nguồn M1 & CI) | 3.11 / 3.12 | Theo cấu hình CI của kho mã nguồn M1 |
| Python (Biên dịch báo cáo CI) | 3.14.1 | Theo `.github/workflows/deploy-book.yml` |
| Jupyter Book (`mystmd`) | 2.1.7 | Kèm Node.js 22.17.0 để dựng trang HTML tĩnh |
| `pandas` | >= 2.0.0 | Xử lý bảng và tính toán phân phối |
| `pyarrow` | >= 14.0 | Đọc/ghi Parquet với schema Arrow tường minh (`m1-tables-v3`) |
| `matplotlib` / `seaborn` | >= 3.8.0 / >= 0.13.0 | Sinh biểu đồ phân phối và hiệu năng trong notebook |
| `psutil` | >= 5.9 | Lấy mẫu RSS tiến trình crawler và RAM toàn hệ thống |

## 4. Danh mục tài liệu tham khảo

```{bibliography}
:filter: docname in docnames
```
