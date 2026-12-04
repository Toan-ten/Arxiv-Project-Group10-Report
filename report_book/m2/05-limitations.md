# Hạn chế và điều kiện diễn giải

## Phạm vi hiện tại

M2 đang được nhóm vận hành trên Colab. Báo cáo chưa tích hợp snapshot đã kiểm định của campaign đang chạy. Các trang phương pháp mô tả kiến trúc và yêu cầu đầu ra, không chứng nhận toàn corpus đã được xử lý.

## Các trạng thái phải giữ riêng

- **Strict success:** outcome strict của parser; vẫn kiểm bibliography quality và conflicts riêng.
- **Partial success:** chỉ có phần nội dung được khôi phục; không cộng vào strict success.
- **Empty/no-TeX:** version có record hợp lệ nhưng không có TeX để phân tích.
- **Bibliography-only, failed, pending:** không suy thành thành công toàn văn hoặc 0 elements đo được.

`scope_complete` của một campaign không tự có nghĩa dataset đạt mọi yêu cầu học phần. Không suy runtime từ branch HEAD; dùng parser SHA, helper SHA, fingerprint và input identity trong artifact thực tế.

## Dữ liệu cần tích hợp ở đợt tiếp theo

Nhận snapshot batch/cohort đã đóng: manifest/definition, kết quả từng publication/version, ba bảng Parquet, checksum/receipt, aliases và bibliography conflicts, benchmark events và tài nguyên. Không đọc hoặc sửa checkpoint đang được Colab ghi.

Coverage phải đối chiếu với inventory M1. Số đếm trước/sau dedup dùng cùng tập version; benchmark tách fresh parse, cache/recovery và export. Phép đo process riêng không đại diện RAM toàn cây tiến trình.

Hợp đồng tiếp nhận artifact: [hướng dẫn dữ liệu báo cáo](data-contract.md).
