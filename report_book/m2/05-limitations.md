# Giới hạn, khả năng tái lập và thảo luận

## Xác minh cấu trúc và độ đúng ngữ nghĩa

Bộ dữ liệu cuối của nhóm đã đầy đủ trong phạm vi cohort được công bố và có tệp đánh dấu hợp nhất đã xác minh. Bản tổng hợp vẫn khai báo `dataset_ready=false`. Phạm vi xác minh giới hạn của tệp đánh dấu không được mở rộng thành khẳng định rằng toàn bộ LaTeX đã được diễn giải đúng hoặc mọi bài báo đều có nội dung chính được phân tích strict.

Bốn kết quả cuối được giữ riêng. Strict success là nhánh được parser gốc chấp nhận theo điều kiện nghiêm ngặt. Partial success gồm nội dung chính hữu ích được phục hồi theo hợp đồng yếu hơn. Các bản ghi failed bao gồm nhiều trạng thái gốc khác nhau, kể cả trường hợp không có TeX hợp lệ hoặc không có nguồn. Bản ghi diagnostic-only có bằng chứng nhưng không có nội dung chính xuất ra đạt điều kiện. Chương thống kê trình bày bảng chéo với trạng thái gốc để làm rõ các ý nghĩa này.

## Giới hạn của phục hồi và biểu diễn

Macro chưa biết, hành vi động của package, tệp gốc mơ hồ, môi trường ngoài phạm vi hỗ trợ và định dạng tài liệu tham khảo không đồng nhất vẫn có thể khiến việc diễn giải chưa đầy đủ. Bước phục hồi có thể giữ các đoạn nguồn không diễn giải được hoặc literal trong tệp phụ (sidecar), thay vì coi chúng là văn bản đã chuẩn hóa. Nội dung chính partial không phải cách đọc đầy đủ tài liệu; các chẩn đoán trích dẫn chưa giải quyết cũng không tự được xử lý nhờ hợp nhất tài liệu tham khảo.

Trường `quality` là nhãn từ nguồn, không phải điểm độ chính xác đã đo. Bộ dữ liệu hợp nhất không cung cấp tập đánh giá ngữ nghĩa được gán nhãn thủ công. Báo cáo không tạo ra precision/recall hoặc tỷ lệ đúng từ kết quả kiểm tra cấu trúc.

Độ bao phủ ở cấp bài báo được tính trên những bản ghi phiên bản thực sự được cung cấp. Chuỗi liên tục từ v1 đến phiên bản lớn nhất được ghi nhận không chứng minh rằng bên ngoài snapshot không có phiên bản mới hơn. Snapshot M1 và M2 có thể thuộc các giai đoạn thu thập khác nhau; báo cáo không âm thầm ghi đè hoặc đối soát lại kết quả M1.

## Diễn giải benchmark

Benchmark chính được tái lập từ các bản ghi đo thực tế theo cohort và thành viên. Tổng wall time của các cohort đo lượng thời gian công việc cộng dồn; đây không phải thời gian thực trôi qua khi bốn thành viên chạy song song. Khác biệt về số phiên bản, cấu trúc tài liệu, lần thử lại, phục hồi và điều kiện phần cứng/môi trường chạy hạn chế việc so sánh nguyên nhân hiệu năng giữa các thành viên.

RSS được lấy mẫu mỗi 100 ms trên tiến trình điều phối và các tiến trình con. Trang bộ nhớ dùng chung có thể bị tính nhiều lần và đỉnh ngắn có thể bị bỏ sót. Thống kê của nhóm là mẫu lớn nhất quan sát được, không phải tổng các đỉnh độc lập hoặc mức bộ nhớ cực đại chính xác của toàn hệ thống. Chưa có số đo bộ nhớ trung bình và dung lượng đĩa cực đại.

Tổng dung lượng của mười hai tệp đầu ra thành viên khác với dung lượng của ba tệp hợp nhất toàn nhóm. Phạm vi và đơn vị được báo cáo riêng. Các bản tổng hợp tài nguyên được cung cấp chưa xác nhận độc lập điều kiện chạy Google Colab chỉ dùng CPU; vẫn cần bằng chứng cấu hình môi trường chạy.

## Các phép đo deduplication còn thiếu

Số phần tử và mục tài liệu tham khảo trước deduplication (khử trùng lặp) chưa được đo độc lập. Không thể dùng số cạnh hierarchy để thay thế khi chưa chứng minh quan hệ giữa số lần xuất hiện trong từng phiên bản, nút cấu trúc và phần tử sau deduplication. Việc phục hồi tài liệu tham khảo cũng khiến các bộ đếm chỉ dựa trên strict của từng phiên bản không tạo thành mẫu số đầy đủ.

Lần chạy sau cần ghi nhận, trên cùng một phạm vi bài báo/phiên bản đã chốt, số lần xuất hiện sau chuẩn hóa nhưng trước khi gán định danh, số dòng hợp nhất phân biệt được chấp nhận, mục tài liệu tham khảo từ mọi nguồn được tiếp nhận, bản ghi bị loại/chưa giải quyết và dấu vân tay parser/phục hồi chính xác. Các bộ đếm phải được ghi ngay khi chạy hoặc tái dựng từ bằng chứng trung gian đầy đủ, có căn cứ; không ngoại suy từ dung lượng đầu ra cuối.

## Phạm vi tái lập

Bước chuẩn bị báo cáo xác minh checksum nguồn hiện có, đối soát định danh và số đếm CSV/JSON, rồi tạo gói nhỏ không chứa đường dẫn riêng. Khi có `elements.parquet`, bước này chỉ đọc cột `kind` theo batch có giới hạn. Gói được đưa vào Git hỗ trợ CI ngoại tuyến mà không tải Parquet lớn hoặc tệp Drive riêng tư.

Trong lần lập báo cáo này, SHA-256 của toàn bộ `elements.parquet` và số dòng đã được kiểm tra độc lập. Tổng số dòng của các bảng khác được đối chiếu giữa tệp đánh dấu nhóm, manifest, siêu dữ liệu thành viên và bản ghi benchmark; báo cáo chưa tính lại hash độc lập trên toàn bộ các Parquet đó và ZIP cohort gốc. Giới hạn này được ghi rõ, không bị che khuất bởi từ verified.

Xem [hướng dẫn chuẩn bị dữ liệu và build](data-contract.md) để biết chính xác các tệp nguồn, biến môi trường, biên nhận checksum và lệnh thực hiện. Không có pipeline parser nào được chạy trong quá trình chuẩn bị hoặc biên dịch.
