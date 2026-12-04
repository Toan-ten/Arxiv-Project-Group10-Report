# Đầu vào và tái lập báo cáo M2

## Snapshot ngoại tuyến

Hai notebook đọc `../data/m2_summary.json` và `../data/m2_benchmark.json` trong lúc biên dịch. File thiếu hoặc `is_placeholder: true` hiển thị **chưa có số đo**. `null` giữ nguyên ý nghĩa thiếu; số 0 chỉ dùng khi có phép đo bằng 0. JSON hỏng phải báo lỗi, không đổi thành trang kết quả rỗng.

Các artifact hiện có vẫn là placeholder; không lấy thông tin hardware mẫu làm cấu hình benchmark thực. Không chạy parser, gọi API, tải corpus hoặc đọc checkpoint đang được campaign ghi trong lúc build.

## Hợp đồng tiếp nhận

Định dạng đầu vào thực tế đã đối chiếu với `scripts/m2_colab_benchmark.py` của code repository. Cần cung cấp **nguyên một thư mục snapshot đã đóng**, gồm đúng bảy file sau:

| File bắt buộc | Vai trò |
| :--- | :--- |
| `benchmark_summary.json` | Scope, provenance, counts, mẫu số, active time và môi trường từng invocation |
| `benchmark_summary.csv` | Tổng hợp cohort và dòng `ALL_REQUESTED` để đối chiếu |
| `paper_results.csv` | Một dòng/publication/version, trạng thái, audit và worker timing |
| `m2_errors.csv` | Diagnostic quan sát; không suy nguyên nhân từ thông báo |
| `error_statistics.csv` | Nhóm lỗi, tỷ lệ và mẫu số diagnostic/version |
| `report_checksums.json` | SHA-256 của năm file dữ liệu |
| `READY.json` | Xác nhận snapshot đã publish và hash của checksum manifest |

Ưu tiên snapshot `reports/aggregate_0001-0200/snapshot-*/` khi đủ scope toàn nhóm. Snapshot batch/partial vẫn nhập được nhưng giữ nguyên nhãn partial và phạm vi cohort; không cộng các snapshot chồng lấn hoặc cộng phần trăm giữa các batch. Không dùng `.building-*`, folder chưa có READY hoặc chỉ file `LATEST.json`. Chỉ copy snapshot bất biến đã xuất xong, không đọc campaign/checkpoint đang được ghi.

Từ root report repository, dùng Python của venv:

```text
python scripts/import_m2_snapshot.py <thu-muc-snapshot-da-dong>
python scripts/import_m2_snapshot.py <thu-muc-snapshot-da-dong> --apply
python scripts/validate_report.py
python scripts/build_report.py --fresh
```

Lệnh đầu chỉ kiểm tra. `--apply` kiểm READY/checksum, scope, paper/version trùng, số đếm CSV/JSON, audit và mẫu số trước khi cập nhật **chỉ** `data/m2_summary.json`, `data/m2_benchmark.json` và `data/m2_snapshot_receipt.json`. Input cũ được sao lưu trong `.report-build/m2-imports/`. Không tải dữ liệu, không gọi helper/parser và không thay M1. Validation từ chối cặp input cập nhật dở hoặc sửa tay lệch receipt.

Importer chỉ xuất trường tổng hợp và provenance cần thiết; không đưa raw diagnostic paths/Drive URLs vào report. Kiểm checksum xác nhận tính toàn vẹn gói snapshot, không thay full native audit của pipeline. Tables/charts được tính khi build từ hai artifact này; dữ liệu fixture chỉ ở tests, không đi vào report.

Giữ các nhóm trường trình bày hiện có:

| Artifact | Nhóm trường |
| :--- | :--- |
| `m2_summary.json` | `parsing_overview`, `deduplication_metrics`, `hierarchy_distribution`, `parse_errors_analysis` |
| `m2_benchmark.json` | `environment`, `time_metrics`, `memory_metrics`, `storage_metrics` |

Snapshot thật cần campaign/run ID, timestamp, checksum đầu vào, parser/runtime/helper SHAs, scope paper/version và định nghĩa mẫu số. Đây là hợp đồng tiếp nhận đề xuất cho report, không thay đổi schema của parser. Không suy revision đang chạy từ HEAD mới nhất.

Importer đọc các giá trị này từ snapshot thực, giữ cả parser source/fingerprint và các parser SHAs quan sát. Chỉ tỷ lệ audit-verified được trình bày như tỷ lệ đã chứng nhận; raw outcomes và certified outcomes có bảng riêng. Measured active seconds không điền vào trường wall time đầu-cuối.

`successful_parsed_versions` chỉ nhận strict successes đã được xác nhận. Partial, no-TeX, bibliography-only, failed và pending phải phân loại riêng. Số đếm trước/sau dedup dùng cùng tập version; không suy pre-dedup từ các bảng cuối. Coverage đối chiếu inventory M1 đã chốt; không sửa số liệu M1 từ tác vụ này.

Chỉ thay cờ placeholder sau khi snapshot được đối soát. Giữ provenance và nguồn đủ để tái lập kết quả; không thêm secrets, private Drive URLs hoặc raw corpus vào report.

## Phần bảy file trên chưa chứng minh được

- BibTeX trước union có cả nguồn recovery: `bibtex_count` trong CSV chỉ có cho strict successes, không đủ để suy tổng trước union của native output.
- Độ sâu hierarchy và phân bố kind: cần các shard `native/<cohort>/run-*/data/elements/part-*.parquet` và `.../hierarchy/part-*.parquet` của cùng scope, kèm `definition.json`, `output_checksums.json` và provenance đã audit. `.../bibtex/part-*.parquet` dùng kiểm chi tiết bibliography.
- RAM trung bình/đỉnh toàn cây tiến trình, disk đỉnh, dung lượng cuối và wall đầu-cuối: cần log đo thực có timestamp, units, sampling interval và scope. Không đổi `peak_rss_kib_linux` của process cha thành RAM cả hệ thống; không suy lại phép đo chưa được ghi.

Các trường này tiếp tục là chưa có số đo cho đến khi có bằng chứng phù hợp. Snapshot complete không đồng nghĩa mọi chỉ số benchmark đã có hoặc mọi version thành công.

## Biên dịch

Hai notebook M2 dùng kernel `python3` và frontmatter `execute.cache: false`. Build có `--execute` thực thi lại từ artifact, không chỉ render saved outputs. Xem [hạn chế và điều kiện diễn giải](05-limitations.md).
