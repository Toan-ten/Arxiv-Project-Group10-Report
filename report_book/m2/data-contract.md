# Đầu vào và tái lập báo cáo M2

## Snapshot ngoại tuyến

Hai notebook đọc `../data/m2_summary.json` và `../data/m2_benchmark.json` trong lúc biên dịch. File thiếu hoặc `is_placeholder: true` hiển thị **chưa có số đo**. `null` giữ nguyên ý nghĩa thiếu; số 0 chỉ dùng khi có phép đo bằng 0. JSON hỏng phải báo lỗi, không đổi thành trang kết quả rỗng.

Các artifact hiện có vẫn là placeholder; không lấy thông tin hardware mẫu làm cấu hình benchmark thực. Không chạy parser, gọi API, tải corpus hoặc đọc checkpoint đang được campaign ghi trong lúc build.

## Hợp đồng tiếp nhận

Giữ các nhóm trường trình bày hiện có:

| Artifact | Nhóm trường |
| :--- | :--- |
| `m2_summary.json` | `parsing_overview`, `deduplication_metrics`, `hierarchy_distribution`, `parse_errors_analysis` |
| `m2_benchmark.json` | `environment`, `time_metrics`, `memory_metrics`, `storage_metrics` |

Snapshot thật cần campaign/run ID, timestamp, checksum đầu vào, parser/runtime/helper SHAs, scope paper/version và định nghĩa mẫu số. Đây là hợp đồng tiếp nhận đề xuất cho report, không thay đổi schema của parser. Không suy revision đang chạy từ HEAD mới nhất.

`successful_parsed_versions` chỉ nhận strict successes đã được xác nhận. Partial, no-TeX, bibliography-only, failed và pending phải phân loại riêng. Số đếm trước/sau dedup dùng cùng tập version; không suy pre-dedup từ các bảng cuối. Coverage đối chiếu inventory M1 đã chốt; không sửa số liệu M1 từ tác vụ này.

Chỉ thay cờ placeholder sau khi snapshot được đối soát. Giữ provenance và nguồn đủ để tái lập kết quả; không thêm secrets, private Drive URLs hoặc raw corpus vào report.

## Biên dịch

Hai notebook M2 dùng kernel `python3` và frontmatter `execute.cache: false`. Build có `--execute` thực thi lại từ artifact, không chỉ render saved outputs. Xem [hạn chế và điều kiện diễn giải](05-limitations.md).
