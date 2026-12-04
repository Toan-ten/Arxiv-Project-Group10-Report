# Giai đoạn 2: Phân tích cấu trúc phân cấp và chuẩn hóa

Giai đoạn 2 chuyển mã nguồn LaTeX qua nhiều phiên bản của mỗi bài báo thành các phần tử nội dung có thể tái sử dụng, cây phân cấp (hierarchy) riêng cho từng phiên bản và các bản ghi tài liệu tham khảo đã hợp nhất. Chương này trình bày bộ dữ liệu hợp nhất đã hoàn tất của Nhóm 10 cùng kết quả đo hiệu năng (benchmark) thực tế. Các chương M1 được giữ nguyên như một snapshot và phần phân tích riêng.

## Phạm vi và bằng chứng

Phạm vi đầu vào gồm các lô (cohort) **0001–0200**, được chia thành bốn khoảng không chồng lấn cho các thành viên. Bước chuẩn bị kiểm tra từng mã cohort, định danh bài báo/phiên bản, phân công thành viên và các số liệu tổng hợp giữa những tệp CSV/JSON được cung cấp. Các trang thống kê và hiệu năng tính bảng, biểu đồ trong quá trình biên dịch từ một gói dữ liệu trích gọn đã kiểm tra tính toàn vẹn.

Nguồn chính là [bộ dữ liệu cuối của nhóm](https://drive.google.com/drive/folders/1vVUHn52LH-GTjs_nr-P5vyKgGnDXkEsZ), trong `merged-m2-group10-full-cohorts-0001-0200/`, và [kết quả đo benchmark](https://drive.google.com/drive/folders/1Aon9BATTTOSKaKxECLxxwyzPiZXMp9Tq). `GROUP_MERGE_COMPLETE.json` được đối chiếu với SHA-256 của `manifest.json`; các tệp nguồn được tham chiếu cũng được kiểm tra trước khi chuẩn bị đầu vào cho báo cáo.

:::{important} Xác minh cấu trúc có phạm vi giới hạn
Tệp đánh dấu hợp nhất ghi `verified=true`, trong khi bản tổng hợp ghi `dataset_ready=false`. Phạm vi xác minh của bước hợp nhất gồm các tệp đánh dấu/siêu dữ liệu nguồn, schema, số dòng, tính nhất quán CSV/JSON và các byte được sao chép. Việc xác minh ZIP của từng cohort được kế thừa từ quá trình xử lý của thành viên; báo cáo không lặp lại kiểm tra này một cách độc lập. Hai cờ trên đều không chứng nhận mọi bài báo đã được diễn giải đầy đủ, đúng ngữ nghĩa. Kết quả một phần vẫn được giữ ở mức một phần.
:::

## Kiến trúc xử lý

![Quy trình M2: bằng chứng nguồn đã xác minh, xử lý root/include trong phạm vi hỗ trợ, các nhánh strict và partial, bí danh tài liệu tham khảo, hợp nhất, kiểm tra và xuất dữ liệu.](pipeline.svg)

Bộ phân tích gốc tạo kết quả strict khi có thể xác lập ngữ nghĩa LaTeX trong phạm vi hỗ trợ. Một nhánh phục hồi/coverage-first riêng, chỉ bật khi được lựa chọn, sử dụng cặp bằng chứng nguồn và kết quả strict. Nhánh này có thể giữ lại các vùng nội dung chính hữu ích mà không nới lỏng điều kiện strict success. Vì vậy, bản ghi cuối phân biệt `strict_success` (thành công theo điều kiện nghiêm ngặt), `partial_success` (thành công một phần), `failed` (không đạt) và `diagnostic_only` (chỉ có thông tin chẩn đoán).

## Ba bảng đầu ra

- **elements:** các bản ghi nội dung trong phạm vi một bài báo, gồm `element_id`, `arxiv_id`, `kind` và `content`. Nội dung lặp sau chuẩn hóa có thể dùng chung định danh qua các phiên bản. Nút gốc tài liệu vẫn giữ định danh phiên bản khi cách triển khai yêu cầu.
- **hierarchy:** các liên kết riêng cho từng phiên bản, gồm `arxiv_id`, `version`, `element_id` và `parent_id`. Tái sử dụng một phần tử không làm mất vị trí của nó trong cây của mỗi phiên bản.
- **bibtex:** tài liệu tham khảo trong phạm vi một bài báo, với `citation_key` chuẩn, loại mục và các trường thư mục hiện có. Tiêu đề, tác giả, năm, DOI, tạp chí hoặc URL bị thiếu vẫn được giữ là thiếu, không phỏng đoán.

Arrow schema gốc được rà soát yêu cầu các trường định danh không được null; `elements.content` và các trường mô tả tài liệu tham khảo có thể null. Bước kiểm tra xác nhận đúng các cột, định danh, quan hệ sở hữu, liên kết/chu trình hierarchy và khóa tài liệu tham khảo trước khi ghi rồi đọc lại các bảng.

Xem tiếp [phương pháp](02-pipeline.md), [thống kê dữ liệu](03-statistics.ipynb), [hiệu năng](04-benchmark.ipynb), [giới hạn](05-limitations.md) và [hướng dẫn tái lập](data-contract.md).
