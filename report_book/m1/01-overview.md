# Tổng quan và phạm vi thu thập

## 1. Mục tiêu và kiến trúc pipeline 5 pha của Giai đoạn 1

Giai đoạn 1 xây dựng tập dữ liệu thô từ kho lưu trữ mở arXiv và đồ thị trích dẫn Semantic Scholar để làm đầu vào cho bước phân tích cú pháp ở Giai đoạn 2 và mô hình đối sánh trích dẫn ở Giai đoạn 3.

Mốc mã nguồn vận hành chốt cho Giai đoạn 1 (đối chiếu ngày 02/12/2026): nhánh `main` tại `09ef066`, mã thực thi (`M1_RUNTIME_COMMIT`) ghim tại `54e13ad` (`54e13ad6ef806546e8c720341c5d502f3f306f35`), và commit cấu hình sổ tay Colab `014ea31`. Sổ tay Colab nhập các API công khai từ `src.m1_workflow` (xuất lại từ `src.m1_phases`, triển khai nội bộ trong `src.m1_phase_modules`) để điều phối pipeline 5 pha tuần tự:

```{mermaid}
flowchart LR
    P1["1. Pha arXiv<br/>run_m1_arxiv_member()<br/>Kaggle index + Atom lô 20<br/>Tải /src/{id}vN & lọc ảnh"] --> P2["2. Pha Semantic Scholar<br/>run_m1_s2_member()<br/>batch_m1 lô 100<br/>+ fallback phân trang"]
    P2 --> P3["3. Pha kiểm định<br/>run_m1_validation_member()<br/>Quy tắc m1-validation-v2<br/>Hợp nhất S2 trong bộ nhớ"]
    P3 --> P4["4. Pha chuẩn hóa<br/>run_m1_normalization_member()<br/>Hợp đồng m1-tables-v3<br/>Bảng làm việc & BBL audit"]
    P4 --> P5["5. Xuất bản chính thức<br/>run_m1_official_export_member()<br/>Kiểm _official_blockers<br/>Shard Parquet & manifest"]
```

Trách nhiệm từng pha:
1. **Thu thập arXiv (`run_m1_arxiv_member()`):** Yêu cầu `KAGGLE_API_TOKEN` để chuẩn bị và xác minh snapshot/index Kaggle trước khi discovery. Quét toàn bộ 20.000 vị trí ID được giao qua Atom API (`id_list` tối đa 20 ID/request), xác định danh sách mọi phiên bản (`v1..vN`), tải từng phiên bản qua `https://export.arxiv.org/src/{id}vN`, loại bỏ tệp hình ảnh và áp dụng chính sách trích xuất `source-extract-v2`, `html-submission-v1`, `zip-signature-v1`, `bbl-exception-v1`.
2. **Thu thập Semantic Scholar (`run_m1_s2_member()`):** Yêu cầu `SEMANTIC_SCHOLAR_API_KEY`. Gọi chiến lược `batch_m1` (lô tối đa 100 ID) lấy metadata và references, tự động chuyển về phân trang đối với bài thiếu danh sách hoặc lệch `referenceCount`, lưu toàn bộ bằng chứng vào checkpoint S2 độc lập (không ghi đè corpus arXiv).
3. **Kiểm định bằng chứng (`run_m1_validation_member()`, quy tắc `m1-validation-v2`):** Khôi phục archive từng lô vào ổ cục bộ để kiểm tra SHA-256 và hợp đồng lưu trữ, đối soát checkpoint S2, hợp nhất metadata hiệu lực trong bộ nhớ qua `s2_integration.effective_metadata()`, phân loại `ready_for_m2`, `ready_for_m3`, `source_exceptions` và sinh `evidence_fingerprint`.
4. **Chuẩn hóa tạo bảng làm việc (`run_m1_normalization_member()`, hợp đồng `m1-tables-v3`):** Chiếu dữ liệu sang hai bảng làm việc `papers.parquet`, `references.parquet` cùng `coverage.csv`, `reference_conflicts.json`, `normalization_report.json` và kiểm toán/chuyển đổi ngoại lệ `.bbl` ngoài corpus.
5. **Xuất bản chính thức (`run_m1_official_export_member()`):** Chỉ cho phép xuất `official/data/{papers,references}/part-*.parquet` và `official/manifest.json` khi toàn bộ điều kiện trong `_official_blockers` đều trống (kiểm định hoàn tất, mọi ID sẵn sàng/không tồn tại/ngoại lệ source có ghi chú, không còn lô S2 dở dang, `evidence_fingerprint` giữa kiểm định và chuẩn hóa khớp nhau). Ngoài ra, hàm `run_m1_member()` hỗ trợ chạy tuần tự từ pha 1 đến pha 4 trên cùng phạm vi.

## 2. Phạm vi phân công theo thành viên và nguyên tắc thu thập

Nhóm 10 phụ trách bốn dải số hiệu arXiv liên tục trong năm 2025, cấu hình tập trung tại tệp `config/group10_id_ranges.json` và nạp tất định qua `src.id_ranges` và `build_member_selection()`:

| **Thành viên** | **Dải arXiv ID được giao** | **Số vị trí ID** | **Phân lô (`cohort`)** | **Tháng nộp chính** |
| :--- | :--- | ---: | :--- | :--- |
| Trần Văn Tấn Khôi | `2508.07872` – `2508.12871` | 5.000 | Lô 1 – 50 | Tháng 08/2025 |
| Lê Thành Đạt | `2507.16659` – `2507.21658` | 5.000 | Lô 51 – 100 | Tháng 07/2025 |
| Nguyễn Văn Toàn | `2502.08235` – `2502.13234` | 5.000 | Lô 101 – 150 | Tháng 02/2025 |
| Trương Tuấn Anh | `2501.02642` – `2501.07641` | 5.000 | Lô 151 – 200 | Tháng 01/2025 |

Tổng quy mô khảo sát là **20.000 vị trí ID ứng viên** (200 lô, mỗi lô 100 ID), không phân biệt chuyên ngành (Q&A câu 1). Cả nhóm vận hành thống nhất cùng một pipeline, mã nguồn và hợp đồng xuất bảng; sau đó tách dữ liệu theo phạm vi của từng thành viên khi công bố (Q&A câu 5). Với mỗi bài báo hợp lệ, hệ thống tải toàn bộ các phiên bản hiện có; bài báo chỉ nộp một lần được gán hậu tố `v1`.

### Ngày thu thập và mốc checkpoint (theo Q&A câu 23.3)

Các bảng dưới đây trích dữ liệu từ `data/m1_crawl_timeline.csv`, sinh bằng `scripts/m1_crawl_timeline.py` trên cùng bộ bằng chứng với benchmark. Mốc thời gian giữ nguyên UTC. Biên đầu/cuối là dấu thời gian đã quan sát trong `session_envelopes` và `stage_observations`; khoảng giữa hai biên có thể gồm ngày nghỉ, nhiều runtime và phiên bị ngắt, nên không phải thời gian thực thi liên tục.

| Thành viên | Pha | Bắt đầu đầu tiên (UTC) | Kết thúc đã biết cuối cùng (UTC) | Phiên pipeline |
| :--- | :--- | :--- | :--- | ---: |
| Trần Văn Tấn Khôi | arXiv | 2026-11-12T15:15:23.029552+00:00 | 2026-11-14T10:22:47.937601+00:00 | 19 |
| Trần Văn Tấn Khôi | Semantic Scholar | N/A | N/A | 0 |
| Trần Văn Tấn Khôi | Kiểm định | N/A | N/A | 0 |
| Trần Văn Tấn Khôi | Chuẩn hóa | N/A | N/A | 0 |
| Trần Văn Tấn Khôi | Xuất chính thức | N/A | N/A | 0 |
| Lê Thành Đạt | arXiv | 2026-11-12T13:45:38.265957+00:00 | 2026-12-01T02:00:50.078987+00:00 | 30 |
| Lê Thành Đạt | Semantic Scholar | 2026-11-14T00:37:25.550763+00:00 | 2026-12-01T03:05:34.394724+00:00 | 5 |
| Lê Thành Đạt | Kiểm định | 2026-11-15T22:29:42.100895+00:00 | 2026-12-01T03:57:34.280319+00:00 | 5 |
| Lê Thành Đạt | Chuẩn hóa | N/A | N/A | 0 |
| Lê Thành Đạt | Xuất chính thức | N/A | N/A | 0 |
| Nguyễn Văn Toàn | arXiv | 2026-11-13T06:34:09.027219+00:00 | 2026-11-30T10:42:51.673468+00:00 | 7 |
| Nguyễn Văn Toàn | Semantic Scholar | 2026-11-15T05:09:52.991507+00:00 | 2026-11-30T11:05:50.743278+00:00 | 6 |
| Nguyễn Văn Toàn | Kiểm định | 2026-11-15T15:26:32.238591+00:00 | 2026-11-30T12:09:10.905539+00:00 | 8 |
| Nguyễn Văn Toàn | Chuẩn hóa | N/A | N/A | 0 |
| Nguyễn Văn Toàn | Xuất chính thức | N/A | N/A | 0 |
| Trương Tuấn Anh | arXiv | 2026-11-12T13:06:02.305080+00:00 | 2026-11-29T18:34:59.046847+00:00 | 12 |
| Trương Tuấn Anh | Semantic Scholar | 2026-11-13T12:47:21.946899+00:00 | 2026-11-29T20:55:09.781548+00:00 | 5 |
| Trương Tuấn Anh | Kiểm định | 2026-11-15T05:55:29.770168+00:00 | 2026-11-30T10:46:35.091978+00:00 | 17 |
| Trương Tuấn Anh | Chuẩn hóa | N/A | N/A | 0 |
| Trương Tuấn Anh | Xuất chính thức | N/A | N/A | 0 |
| Trương Tuấn Anh | Audit cũ | 2026-11-12T19:26:37.907675+00:00 | 2026-11-14T15:30:53.154773+00:00 | 6 |

Số phiên theo thành viên lần lượt là **19, 40, 21 và 40** (tổng **120 `session_id` pipeline**). Tệp `session_envelopes` hiện không có trường ghi môi trường (`testbed`), nên **0/120 phiên được xác nhận tường minh bằng trường đo** (`UNVERIFIED`). Việc xác định chiến dịch chạy trên Google Colab CPU được suy luận gián tiếp từ chốt chặn mã nguồn của sổ tay M1 (commit `1fe51d7` ngày 08/11/2026 và `fce6abe` ngày 11/11/2026: chủ động `raise` khi `COLAB_GPU=1` hoặc `COLAB_TPU_ADDR` và bắt buộc `google.colab.userdata`) cùng đường dẫn lưu trữ `/content/drive/MyDrive/...`; chi tiết đối chiếu nằm tại chương đánh giá hiệu năng. Các lần gọi pha có thể dùng chung kernel, nên chưa xác định được số phiên Colab vật lý. Pha chuẩn hóa và xuất chính thức chưa có envelope/observation: số 0 chỉ nghĩa là chưa có phép đo phiên, dù ba thành viên đã có bảng xuất chính thức. Sáu phiên audit cũ của Trương Tuấn Anh được giữ riêng.

#### Mốc discovery và danh sách phiên bản

| Thành viên | Timestamp sớm nhất trong log (UTC) | Timestamp cuối đã ghi về discovery/phiên bản (UTC) | ID có timestamp / ID được giao |
| :--- | :--- | :--- | ---: |
| Trần Văn Tấn Khôi | 2026-11-12T15:22:18.737995+00:00 | 2026-11-15T07:58:54.894205+00:00 | 5000 / 5000 |
| Lê Thành Đạt | 2026-11-12T13:52:01.961213+00:00 | 2026-12-01T02:00:32.197447+00:00 | 5000 / 5000 |
| Nguyễn Văn Toàn | 2026-11-13T06:38:07.587424+00:00 | 2026-11-30T10:42:05.293561+00:00 | 5000 / 5000 |
| Trương Tuấn Anh | 2026-11-12T13:10:17.617996+00:00 | 2026-11-29T18:34:40.696975+00:00 | 5000 / 5000 |

Các mốc trên lấy từ `discovery.query_started_at`, `queried_at`, `reverified_at` và `revision_history.retrieved_at` trong attempt log. Khi dùng cache, `retrieved_at` giữ ngày truy xuất gốc. Danh sách phiên bản có mốc riêng theo từng ID; timestamp cuối bảng là biên của bằng chứng, **không phải ngày chốt đồng loạt 5.000 ID** và không chứng nhận các phiên bản được cập nhật sau đó. Cả bốn thành viên đều còn attempt log chưa ghép được với phiên, nên số phiên discovery trong CSV để trống. Riêng Trần Văn Tấn Khôi có timestamp log tới 15/11, vượt biên envelope arXiv 14/11; không suy thêm phiên hoặc runtime cho log này.

#### Checkpoint và mốc xuất bảng

Các giá trị dưới đây trích từ `updated_at` của checkpoint arXiv/S2 và `created_at` của manifest official. Bản tổng hợp kèm đường dẫn và SHA-256 nguồn nằm tại `local_runs/m1_final_2026-12-02/benchmark_I/crawl_timeline_evidence.json` trong workspace đối chiếu.

| Thành viên | Checkpoint arXiv cuối (UTC; số lô) | Checkpoint S2 cuối (UTC; số lô) | Xuất official (UTC) |
| :--- | :--- | :--- | :--- |
| Trần Văn Tấn Khôi | 2026-11-14T10:22:07.232429+00:00; 50 lô | N/A; 0 lô | N/A |
| Lê Thành Đạt | 2026-12-01T02:00:47.875204+00:00; 50 lô | 2026-12-01T03:05:32.210370+00:00; 50 lô | 2026-12-01T04:08:47.486588+00:00 |
| Nguyễn Văn Toàn | 2026-11-30T10:42:49.539425+00:00; 50 lô | 2026-11-30T11:05:48.615525+00:00; 50 lô | 2026-11-30T12:21:41.910518+00:00 |
| Trương Tuấn Anh | 2026-11-29T18:34:56.945082+00:00; 50 lô | 2026-11-29T20:55:07.691684+00:00; 50 lô | 2026-11-30T10:56:18.689137+00:00 |

Checkpoint chỉ chứng minh mốc ghi tiến độ; manifest chỉ chứng minh mốc xuất bảng. Không dùng hai mốc này để suy ngày discovery hoặc thời gian chạy.

:::{note}
**Trạng thái đối chiếu: INCOMPLETE.** Trần Văn Tấn Khôi hiện chỉ có bằng chứng arXiv cũ (`f905c40`), chưa có export/validation bằng runtime chốt `54e13ad` trong bộ dữ liệu này. Theo thông tin bàn giao, lượt S2 → export đang chạy lại trên Drive khác; chưa có artifact để kiểm chứng. Ba manifest official còn lại ghi runtime `54e13ad`, nhưng lịch sử chạy vẫn gồm runtime cũ: 86/120 phiên lệch runtime chốt, 24/120 phiên không xác định runtime, 56/120 phiên thiếu ít nhất một phần mẫu RSS hoặc RAM hệ thống. Danh sách từng phiên, commit và cờ thiếu bằng chứng được trình bày trong chương benchmark; CSV giữ đầy đủ commit, không nội suy số liệu còn thiếu.
:::

## 3. Chiến lược tập mẫu thử nghiệm tất định

Trước khi chạy trên toàn bộ 20.000 vị trí ID, module `src.pilots` cung cấp hai tập mẫu tất định (từ `config/pilots/`):

- **Tập mẫu kiểm thử khói (`pilot_10`):** Gồm 10 ID ứng viên (2 ID biên đầu/cuối mỗi dải của 4 thành viên cộng thêm 2 điểm giữa tại `2508.10371` và `2507.19158`) dùng để kiểm tra kết nối, quyền ghi đĩa và cơ chế dừng HTTP.
- **Tập mẫu kiểm chuẩn vận hành (`pilot_500`):** Gồm 125 ID trải đều trên mỗi dải (500 ID toàn nhóm) dùng để kiểm tra trước tài nguyên RAM, đĩa và logic đóng gói lô. Theo Q&A câu 16, kết quả benchmark chính thức vẫn bắt buộc đo trên trọn bộ 20.000 vị trí ID của cả nhóm.

## 4. Tổ chức dữ liệu làm việc

Dữ liệu thu thập cục bộ tuân thủ hợp đồng lưu trữ phiên bản 2 (`contract_version = 2`). Mỗi bài báo nằm trong một thư mục riêng đặt tên qua hàm `arxiv_id_to_folder_key()` (thay dấu chấm bằng dấu gạch nối):

```text
working_corpus/
└── 2501-02642/
    ├── manifest.json
    ├── metadata.json
    ├── references.json
    ├── v1/
    │   ├── main.tex
    │   └── references.bib
    └── v2/
        ├── main.tex
        └── references.bib
```

Chức năng của từng tệp trong thư mục bài báo:
- `manifest.json`: Lưu trạng thái tổng hợp (`status`, `discovery_status`, `version_status`, `metadata_status`, `references_status`), chi tiết từng phiên bản trong `versions` (`status`, `source_status`, `files`, `file_checksums` SHA-256, `archive_bytes`, `extracted_bytes`, `kept_bytes`, `removed_files`, `bbl_policy`, `extraction_policy`, `policy_reopen_history`, nhật ký lỗi) và mã phân công thành viên (`mssv`) theo cấu hình nội bộ.
- `metadata.json`: Lưu tiêu đề, danh sách tác giả, ngày nộp bản đầu (`submission_date`), danh sách ngày cập nhật (`revised_dates`), nơi công bố (`venue`), danh sách phiên bản (`versions`) và nguồn gốc dữ liệu (`provenance`).
- `references.json`: Lưu toàn bộ danh mục tài liệu tham khảo thô lấy từ Semantic Scholar (bao gồm cả các mục không có arXiv ID), `provenance` và `coverage` (`complete`, `continuation`, `reported_total`, `retrieved_count`).

Quy tắc lưu trữ phiên bản:
- Mọi phiên bản đã phát hiện đều có bản ghi trạng thái trong `manifest.json`, kể cả khi không có thư mục `vN/` trên đĩa.
- Thư mục `vN/` lưu nguyên vẹn từng byte và đường dẫn tương đối của tệp `.tex`, `.bib`; tệp `.bbl` chỉ giữ lại trong corpus khi thỏa ngoại lệ `bbl-exception-v1` (phiên bản không có `.bib`, không có `\bibitem` ngoài comment và chuyển đổi cục bộ sang `.bib` không an toàn/thất bại).
- Các phiên bản chỉ có PDF, PostScript hoặc HTML nén gzip (`html-submission-v1`) được ghi nhận `status = "no_tex_source"` với danh sách tệp rỗng.

## 5. Lược đồ hai bảng dữ liệu xuất bản (`m1-tables-v3`)

Từ bằng chứng corpus và checkpoint S2, module `src.m1_tables` chiếu dữ liệu sang hai bảng Parquet theo hợp đồng `m1-tables-v3` (khai báo schema Arrow tường minh):

Bảng `papers`: mỗi bài phát hiện tồn tại có metadata hợp lệ đều có một hàng (kể cả khi source một phiên bản gặp lỗi vĩnh viễn theo Q&A 23.2).

| **Tên cột** | **Kiểu dữ liệu** | **Ràng buộc** | **Ý nghĩa** |
| :--- | :--- | :--- | :--- |
| `arxiv_id` | String | Non-null (`nullable=False`), khóa chính | Số hiệu gốc của bài báo, ví dụ `2501.02642` |
| `title` | String | Nullable | Tiêu đề đã gộp khoảng trắng và bỏ ký tự điều khiển |
| `authors` | List of Strings | Nullable | Danh sách họ tên tác giả |
| `submission_date` | String | Nullable | Ngày nộp bản đầu tiên dạng `YYYY-MM-DD` (UTC) |
| `revised_dates` | List of Strings | Nullable | Danh sách ngày cập nhật các phiên bản tiếp theo (`YYYY-MM-DD` UTC) |
| `venue` | String | Nullable | Nơi xuất bản (ưu tiên `journal-ref` Kaggle, rồi S2; bỏ `ArXiv`/`arXiv.org`/`CoRR`) |

Bảng `references`: chỉ nhận các mục trích dẫn thuộc bài có `references` S2 `complete` và có `ref_arxiv_id` hợp lệ (sau khi gộp cạnh trùng `(arxiv_id, ref_arxiv_id)`).

| **Tên cột** | **Kiểu dữ liệu** | **Ràng buộc** | **Ý nghĩa** |
| :--- | :--- | :--- | :--- |
| `arxiv_id` | String | Non-null (`nullable=False`) | Số hiệu arXiv của bài báo đi trích dẫn |
| `ref_arxiv_id` | String | Non-null (`nullable=False`) | Số hiệu arXiv của tài liệu được trích dẫn (gồm cả ID kiểu cũ trước 2007) |
| `ref_title` | String | Nullable | Tiêu đề tài liệu được trích dẫn đã làm sạch khoảng trắng |
| `ref_authors` | List of Strings | Nullable | Danh sách tác giả của tài liệu được trích dẫn |
| `ref_submission_date` | String | Nullable | Ngày công bố/nộp dạng `YYYY-MM-DD` UTC (chiếu từ `submission_date` rồi `publication_date` S2) |
| `ref_s2_id` | String | Nullable | Định danh `paperId` trên hệ thống Semantic Scholar |
