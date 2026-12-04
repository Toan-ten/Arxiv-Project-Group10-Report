# Phân tích, chuẩn hóa và hợp nhất qua các phiên bản

## Phạm vi bằng chứng

Phần rà soát triển khai bao gồm `src/m2/{latex,parser,bibliography,runner}.py`, các module root/include, `scripts/m2_coverage_first.py` và các kiểm thử liên quan trong kho mã nguồn. Snapshot mã nguồn cục bộ được kiểm tra cho lần cập nhật này là `f8b1574`; đây là mốc tham chiếu khi rà soát, **không phải** SHA chạy thực tế được suy ra cho mọi đợt xử lý của thành viên. Bộ dữ liệu cuối kết hợp bằng chứng strict và đầu ra phục hồi, kể cả các lần hợp nhất dữ liệu của một thành viên qua nhiều đợt chạy. Phạm vi bảo đảm của những bước xác minh này không đồng nghĩa mọi bản ghi đều xuất phát từ một lần chạy parser duy nhất không có lỗi.

Quá trình biên dịch báo cáo không gọi parser hoặc pipeline phục hồi.

## 1. Chọn tệp gốc và lần theo phụ thuộc bắc cầu

Nhánh strict tìm tệp gốc được hỗ trợ có chứa `\documentclass`, dựa trên vai trò tài liệu và bằng chứng từ đồ thị include thay vì chỉ chọn tệp `.tex` đầu tiên. Nhiều tệp gốc độc lập cùng có vẻ hợp lệ, đường dẫn không an toàn hoặc ranh giới tài liệu ngoài phạm vi hỗ trợ có thể dẫn đến trạng thái thất bại được ghi rõ.

Từ tệp gốc đã chọn, bộ phân giải lần theo các tham chiếu `\input` và `\include` được hỗ trợ theo thứ tự trong mã nguồn, kể cả phụ thuộc bắc cầu. Việc xử lý tĩnh có giới hạn bao gồm các khai báo đường dẫn tìm kiếm và dạng include liên quan được hỗ trợ. Chú thích và ngữ cảnh literal/verbatim được xử lý riêng để lệnh nằm trong chú thích không bị coi là phụ thuộc cần đọc. Các lần include lặp vẫn giữ thứ tự xuất hiện, còn danh mục tệp include xác định những tệp đã được đọc.

Các tệp không thể đi tới theo cách diễn giải này được loại khỏi tài liệu phân tích; corpus nguồn không bị xóa hoặc ghi lại. Nhóm không khẳng định hỗ trợ đầy đủ việc thực thi TeX động, mọi package hoặc các bố trí tệp gốc mơ hồ.

## 2. Hierarchy và các đơn vị nội dung

Mỗi phiên bản bắt đầu bằng một nút gốc tài liệu. Các lệnh chia mục tạo hệ tiêu đề lồng nhau; đoạn văn và các thành phần cấu trúc được hỗ trợ tổ chức nội dung bên dưới. Danh sách gạch đầu dòng, đánh số và mô tả giữ cấu trúc danh sách/mục thay vì bị dồn thành một câu.

Parser tách câu văn, công thức toán dạng khối và các khối hình/bảng. Việc tách câu xét đến các ngữ cảnh toán, trích dẫn, viết tắt và literal được hỗ trợ. Xử lý hình/bảng giữ lại chú thích có ý nghĩa và các lệnh khoa học trong phạm vi quy tắc chuẩn hóa; bước này không tái tạo điểm ảnh của những tệp hình đã bị loại khỏi bộ nguồn M1.

Phần cảm ơn và phụ lục vẫn thuộc tài liệu khi cấu trúc nguồn nằm trong phạm vi hỗ trợ. Các vùng tài liệu tham khảo được trích riêng và loại khỏi hierarchy của nội dung chính. Macro chưa biết hoặc môi trường chưa xác minh có thể ngăn diễn giải strict; giữ lại một đoạn nguồn thô không đồng nghĩa đã diễn giải đúng đoạn đó.

Các kiểm thử triển khai được rà soát gồm `test_m2_root_include_round2b.py` (tệp gốc mơ hồ, thứ tự include và đường dẫn tìm kiếm), `test_m2_caption_normalization.py` (mở rộng chú thích có giới hạn, toán, trích dẫn và nhãn), cùng các kiểm thử phân tích/danh sách/tài liệu tham khảo. Đây là bằng chứng từ rà soát mã nguồn; sự tồn tại của các kiểm thử fixture không tự chứng minh độ đúng ngữ nghĩa của toàn bộ dữ liệu.

## 3. Chuẩn hóa định dạng và công thức toán

Các lệnh bao định dạng và bố cục được hỗ trợ được loại bỏ hoặc chuẩn hóa, đồng thời giữ văn bản, phương trình và trích dẫn có ý nghĩa. Việc mở rộng macro literal có giới hạn: không được âm thầm diễn giải các phép mở rộng có chu trình, động hoặc phụ thuộc ngữ cảnh như nội dung khoa học đã biết.

Công thức toán trong dòng được biểu diễn nhất quán bằng dấu phân cách inline; các môi trường toán dạng khối được hỗ trợ được chuẩn hóa thành phần tử block-formula. Cách triển khai bảo vệ các vùng literal/verbatim và không khẳng định mọi cấu trúc TeX đều được chuyển đổi tương đương. Ghi chú chuẩn hóa và bằng chứng nguồn chưa xử lý được vẫn được giữ để rà soát.

## 4. Trích xuất tài liệu tham khảo và thống nhất khóa trích dẫn

Cách triển khai đọc các nguồn `.bib` và nội dung `thebibliography`/`\bibitem` tường minh được hỗ trợ, kèm xử lý `.bbl` có giới hạn và các nhánh phục hồi. Những trường hiện có được trích xuất mà không tạo thêm siêu dữ liệu bị thiếu. Vì vậy, bước phục hồi chỉ tài liệu tham khảo có thể thành công ngay cả khi nội dung chính không đạt điều kiện strict.

Trong phạm vi một bài báo, các tài liệu tham khảo trùng qua nhiều phiên bản được hợp nhất theo quy tắc định danh đã triển khai. Các trường bổ sung cho nhau được gộp; giá trị quan sát có xung đột được ghi nhận. Khóa chuẩn được chọn một cách xác định theo thứ tự phiên bản, ưu tiên bằng chứng strict hơn tài liệu tham khảo phục hồi khi áp dụng. Giữ trường hoặc khóa gặp trước là lựa chọn phục vụ tái lập, không phải bằng chứng độc lập rằng giá trị đó đúng.

Mỗi phiên bản có một bảng ánh xạ bí danh. Các dạng `\cite` được hỗ trợ chỉ được viết lại khi khóa có bằng chứng trong chính phiên bản đó và ánh xạ đến một mục chuẩn hiện có. Trích dẫn chưa biết không được giải quyết bằng cách mượn bằng chứng không liên quan từ phiên bản khác. Ký tự đại diện trong `\nocite{*}` được giữ theo chính sách riêng và không được coi là bằng chứng rằng mọi mục đều đã được sử dụng.

## 5. Phân tích strict và xuất nội dung chính một phần

Bộ chuyển đổi coverage-first, chỉ bật khi được lựa chọn, sử dụng cặp bằng chứng strict/phục hồi đã xác minh và kiểm tra dấu vân tay nguồn, định danh dữ liệu strict cùng các đoạn nguồn. Bộ chuyển đổi không chạy lại parser gốc hoặc thay đổi checkpoint gốc. Kết quả strict success hiện có vẫn giữ là strict; các vùng nội dung chính hữu ích được phục hồi tuân theo một hợp đồng partial riêng.

Trong bộ chuyển đổi `coverage-first-partial-v1` được rà soát, các mảnh văn bản, trích dẫn và toán trong dòng được ghép lại thành câu ứng viên. Tiêu đề, thành phần, danh sách, hình và toán dạng khối được hỗ trợ sử dụng các loại phần tử gốc. Các vùng không diễn giải được/literal có thể được giữ trong tệp phụ (sidecar), nhưng bị loại khỏi phần tử nội dung chính đã diễn giải. Nội dung ngoài tài liệu tham khảo phải đạt ngưỡng tối thiểu: ít nhất 20 từ văn xuôi, hoặc ít nhất 5 từ kèm một vùng công thức/hình có nội dung đáng kể. Ngưỡng này biểu thị nội dung xuất hữu ích; đây không phải ngưỡng bảo đảm đúng ngữ nghĩa.

`test_m2_coverage_first.py` kiểm tra rõ việc giữ nội dung khoa học chưa biết trong sidecar, chẩn đoán trích dẫn trong chính phiên bản, bảo vệ trích dẫn literal, loại nội dung chỉ có nguồn thô/tiêu đề/tài liệu tham khảo, kiểm tra đoạn nguồn và định danh xác định qua các phiên bản. Trường hợp thiếu bằng chứng trích dẫn vẫn được giữ ở mức chẩn đoán. Kết quả cuối `diagnostic_only` không xuất nội dung chính đạt điều kiện; nhãn cuối `failed` cũng có thể giữ một trạng thái không có TeX hợp lệ hoặc không có nguồn từ bản ghi gốc.

## 6. Deduplication phần tử và xuất bản dữ liệu

Định danh phần tử được gán sau các bước làm sạch/chuẩn hóa được hỗ trợ. Nội dung đã chuẩn hóa không thay đổi có thể dùng chung `element_id` trong phạm vi bài báo, trong khi các cạnh hierarchy giữ vị trí riêng của từng phiên bản. Phần tử partial được chấp nhận qua bộ chuyển đổi đã kiểm tra riêng; việc phục hồi tạo được nút không nâng kết quả lên trạng thái strict.

Bộ chạy gốc kiểm tra quan hệ sở hữu, các cột, khóa duy nhất, tham chiếu/chu trình hierarchy và nút gốc tài liệu, rồi ghi và đọc lại các bảng Parquet phẳng. Bước hoàn tất của thành viên và hợp nhất nhóm bổ sung kiểm tra schema/số đếm/checksum trong phạm vi xác định. Pipeline cấu trúc này không chứng minh mọi phương trình, ranh giới mục, câu hoặc tài liệu tham khảo đều được diễn giải đúng.

Số phần tử và mục BibTeX trước hợp nhất chưa được đo độc lập trong benchmark được cung cấp. Vì vậy, báo cáo không ước lượng mức giảm do deduplication từ số cạnh hierarchy, kích thước bảng cuối hoặc số phiên bản.
