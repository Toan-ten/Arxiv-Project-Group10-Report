# Khám phá bài báo và danh sách phiên bản

## 1. Đối sánh các phương thức tiếp cận danh mục arXiv

Bước đầu tiên của quy trình thu thập là kiểm tra sự tồn tại của 20.000 vị trí số hiệu được giao và xác định danh sách mọi phiên bản công bố của từng bài báo. Đề bài giới thiệu ba phương thức tiếp cận danh mục trên arXiv:

| **Phương thức** | **Giao diện và công cụ** | **Đặc điểm kỹ thuật** | **Đánh giá mức độ phù hợp với đồ án** |
| :--- | :--- | :--- | :--- |
| **arXiv API** [@arxiv-api-manual; @arxiv-api-basics] | HTTP/Atom XML (`http://export.arxiv.org/api/query`), HTTP client chuẩn | Hỗ trợ truy vấn theo từ khóa (`search_query`), phân trang, sắp xếp và tra cứu nhiều số hiệu qua `id_list`. Luồng M1 hiện gửi tối đa 20 ID mỗi request, kiểm tra entry theo ID và truy vấn riêng ID thiếu hoặc phản hồi cần cô lập. | **Nguồn xác nhận hiện hành:** Xác nhận inventory theo danh sách ID được giao và trạng thái version tại thời điểm crawl. |
| **Giao thức OAI-PMH** [@oai-pmh-arxiv; @oai-pmh-cutover] | XML Metadata Harvesting (`https://oaipmh.arxiv.org/oai` cập nhật từ 03/2025, thay cho `export.arxiv.org/oai2`), thư viện `Sickle` | Sử dụng các lệnh `Identify`, `ListRecords`, `ListIdentifiers` để thu hoạch hàng loạt theo khoảng ngày (`from`, `until`) và chuyên ngành (`set`). Từ bản cập nhật 03/2025, thẻ phân trang `resumptionToken` không còn chứa kích thước tập hợp và hết hạn sau 24 giờ. | **Không phù hợp cho tra cứu điểm:** Phù hợp để quét toàn kho theo thời gian, không hỗ trợ truy vấn trực tiếp danh sách 20.000 số hiệu chỉ định. |
| **Tập dữ liệu Kaggle** [@kaggle-arxiv] | Tệp snapshot JSON Lines (`Cornell-University/arxiv`), quét tuần tự trên đĩa | Cung cấp inventory metadata có thể lập checksum và candidate index theo đúng ID được giao; snapshot có thể không phản ánh revision mới nhất. | **Nguồn bổ trợ tùy chọn:** Dùng để hỗ trợ lịch sử version sau khi đối chiếu arXiv. Không thay xác nhận discovery hiện hành hoặc bước tải source riêng cho từng version. |

Từ đối sánh trên, nhóm dùng **arXiv API làm nguồn xác nhận inventory hiện hành**, gom tối đa 20 ID mỗi request. Khi Kaggle snapshot hợp lệ, pipeline dựng index và đối chiếu version/ngày; nếu thiếu snapshot hoặc dữ liệu lệch, pipeline dựa vào arXiv và lưu bằng chứng tương ứng. Dù dùng nguồn metadata nào, source vẫn được tải riêng cho từng version qua endpoint versioned của arXiv.

## 2. Truy vấn theo lô và cô lập ID qua arXiv API

Hệ thống gửi yêu cầu HTTP GET tới điểm cuối truy vấn:
$$\text{https://export.arxiv.org/api/query}$$

Các tham số truyền vào gồm:
- `id_list`: Tối đa 20 số hiệu gốc trong một request, ví dụ `2501.02642,2501.02643`.
- `start = 0` và `max_results` bằng số ID trong lô: Nhận các entry cần thiết cho batch.

Máy chủ phản hồi tài liệu Atom XML kèm tiêu đề `Content-Type: application/atom+xml`. Parser ánh xạ từng entry với ID gốc chính xác; kết quả được lưu checkpoint riêng theo paper, nên batch không làm gộp trạng thái của các ID. Nếu lô thiếu entry, không khớp hoặc không thể xác minh đầy đủ, pipeline truy vấn riêng các ID liên quan để cô lập lỗi. Cơ chế này giữ resume theo paper trong khi giảm request ở các lô bình thường.

## 3. Xây dựng bộ phân tích Atom XML bằng thư viện chuẩn

Thư viện bên thứ ba `arxiv.py` [@arxiv-py-github] đã trải qua các thay đổi không tương thích ngược từ phiên bản 2.x lên 4.0.0 (tháng 05/2026), loại bỏ các phương thức cũ như `search.results()`, `Result.download_pdf()` và `Result.download_source()`. Để không phụ thuộc vào thay đổi của thư viện ngoài, nhóm xây dựng trực tiếp module `src.arxiv_client` và `src.arxiv_discovery` bằng thư viện chuẩn Python:

- Module `urllib.request` gửi yêu cầu HTTP kèm định danh `User-Agent` của Nhóm 10 và nhận luồng dữ liệu byte.
- Module `xml.etree.ElementTree` phân tích cây XML theo không gian tên chuẩn của Atom (`http://www.w3.org/2005/Atom`), OpenSearch (`http://a9.com/-/spec/opensearch/1.1/`) và arXiv (`http://arxiv.org/schemas/atom`).

## 4. Xác định danh sách phiên bản từ hậu tố mới nhất

Khi tra cứu một số hiệu gốc như `2501.02642`, arXiv API trả về thông tin của phiên bản mới nhất trong thẻ `<entry>`. Quy trình suy diễn danh sách phiên bản trong `parse_arxiv_response()` gồm ba bước:
1. Đọc định danh phiên bản mới nhất từ thẻ `<id>` hoặc `<link rel="alternate">` (ví dụ `http://arxiv.org/abs/2501.02642v3`).
2. Dùng biểu thức chính quy tách số hiệu gốc `2501.02642` (kiểm tra khớp với số hiệu đã hỏi) và lấy số thứ tự phiên bản lớn nhất $N = 3$.
3. Sinh danh sách đầy đủ các phiên bản từ `v1`, `v2` đến `vN` với trạng thái `version_status = "resolved"`. Nếu bài báo chỉ nộp một lần, hậu tố trả về là `v1` và danh sách gồm đúng một phiên bản `2501.02642v1`. Nếu phản hồi không có hậu tố phiên bản rõ ràng, hệ thống đánh dấu `version_status = "needs_verification"` thay vì tự đoán là `v1`.

## 5. Xử lý các vị trí số hiệu không tồn tại

Trong 20.000 vị trí số hiệu được giao, các số hiệu vượt quá tổng số bài nộp thực tế của tháng hoặc bị hủy trước khi công bố sẽ không tồn tại trên hệ thống.

Khi tra cứu một số hiệu không tồn tại, arXiv API trả về tài liệu Atom XML hợp lệ (HTTP 200) nhưng không chứa thẻ `<entry>` nào. Hàm `parse_arxiv_response()` nhận diện trường hợp này và trả về trạng thái `not_found`. Lưu ý rằng lỗi HTTP 404 hoặc lỗi đứt kết nối mạng được phân loại riêng thành `http_error` / `connection_error`, không bị gộp nhầm thành `not_found`. Trạng thái `not_found` được lưu vào `manifest.json` để giữ nguyên mẫu số 20.000 vị trí khi thống kê toàn cục.
