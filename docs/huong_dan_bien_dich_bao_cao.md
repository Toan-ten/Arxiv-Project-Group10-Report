# Hướng dẫn biên dịch báo cáo

Tài liệu này hướng dẫn chi tiết quy trình cài đặt môi trường, biên dịch kiểm thử trang báo cáo Jupyter Book 2 và triển khai tự động lên GitHub Pages cho đồ án arXiv của Nhóm 10.

## 1. Môi trường kiểm thử

Môi trường kiểm thử gồm Python 3.10 hoặc 3.14, Jupyter Book 2.1.7 và Node.js 22.

Cần có Git, Python và Node.js kèm npm trên máy. Jupyter Book 2 dùng Node.js để chạy MyST và dựng trang website. Nếu chưa có Node.js, tải từ trang chính thức của Node.js.

Kiểm tra trước khi bắt đầu:

```bash
git --version
python --version
node --version
npm --version
```

## 2. Cài đặt thư viện

Mở terminal tại thư mục gốc kho mã nguồn và cài đặt thư viện vào môi trường ảo:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r report_book/requirements.txt
```

Tệp `report_book/requirements.txt` ghim Jupyter Book 2.1.7 cùng toàn bộ thư viện mà bước dựng trang cần, gồm pandas, numpy, matplotlib, matplotlib-inline, seaborn, plotly, ipykernel và pyarrow. Các thư viện này là bắt buộc vì bước dựng trang thực thi lại sổ tay để sinh bảng và biểu đồ, không hiển thị kết quả lưu sẵn.

Tệp `requirements-dev.txt` thêm pytest và PyYAML cho `scripts/validate_report.py` và bộ kiểm thử. Muốn cài toàn bộ môi trường cục bộ, gồm cả poster, dùng tệp `requirements.txt` ở thư mục gốc kho mã nguồn. Quy trình dựng poster, thứ tự bốn bước và danh sách kiểm tra nằm trong `poster/CHECKLIST.md`.

## 3. Biên dịch HTML cục bộ

Dựng trang kèm thực thi sổ tay bằng tệp gốc:

```bash
python scripts/build_report.py --fresh
```

Tệp này tạo kernel riêng, đặt `MPLBACKEND=module://matplotlib_inline.backend_inline`, chạy `jupyter_book build --html --execute --strict --ci`, rồi gọi `scripts/verify_build.py` để kiểm tra định tuyến và ghi bằng chứng vào `.report-build/<dấu thời gian>/`.

HTML được tạo trong thư mục `report_book/_build/html/`. Lệnh `python -m jupyter_book build --html --strict --ci` chạy trực tiếp trong `report_book` chỉ hiển thị kết quả đã lưu và không thực thi mã, nên không dùng để kiểm tra số liệu.

Để xem website trên máy cục bộ, chạy lệnh:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory _build/html
```

Mở địa chỉ http://127.0.0.1:8000 trên trình duyệt để kiểm tra giao diện.

## 4. Triển khai lên GitHub Pages

Quy trình tự động hóa nằm tại `.github/workflows/deploy-book.yml`. Quy trình tự chạy khi đẩy nhánh `main` lên GitHub nếu có thay đổi trong thư mục `report_book/`.

Các bước thiết lập:
1. Mở mục Settings, vào Pages của kho lưu trữ trên GitHub.
2. Tại mục Build and deployment, chọn nguồn là GitHub Actions.
3. Đẩy các thay đổi lên nhánh `main`.
4. Mở thẻ Actions trên GitHub để xem tiến trình dựng và triển khai.
5. Truy cập địa chỉ website chính thức: https://toan-ten.github.io/Arxiv-Project-Group10-Report/

## 5. Cấu trúc thư mục báo cáo

- `myst.yml`: Cấu hình MyST và mục lục TOC của cuốn sách.
- `index.md`: Trang chủ giới thiệu bài toán, quy trình xử lý và phân công nhóm.
- `m1/`: Tổng quan, phương pháp, sổ tay thống kê và đo hiệu năng của Giai đoạn 1.
- `m2/`: Tổng quan, quy trình, sổ tay thống kê và đo hiệu năng của Giai đoạn 2.
- `data/`: Năm tệp số liệu tổng hợp dùng để vẽ bảng và biểu đồ lúc biên dịch.
- `references.bib`: Danh mục tài liệu tham khảo BibTeX.
- `appendix.md`: Hướng dẫn chạy lại quy trình xử lý và cấu hình môi trường.
