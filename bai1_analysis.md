# Bài 1 — Kết quả kiểm tra

## Kết quả

- Có 50 bản ghi dữ liệu (dòng vật lý 2–51; dòng 1 là header).
- Giữ lại 20 đơn hợp lệ, tổng doanh thu **8.796.100 VND**.
- Loại 30 dòng: 22 `STATUS`, 5 `DUPLICATE`, 1 `MISSING_AMOUNT`,
  1 `NEGATIVE_AMOUNT`, 1 `CURRENCY`.
- Khách hàng có doanh thu hợp lệ cao nhất là **C02: 1.890.000 VND**.
- Doanh thu theo khách hàng là doanh thu bán hàng, không phải lợi nhuận.
  Không thể kết luận C02 có lợi nhuận cao nhất hoặc nên nhận toàn bộ ngân sách
  ưu đãi chỉ từ dữ liệu này.

Các kết quả chi tiết nằm trong `clean.csv`, `excluded.csv` và `summary.json`.

## Mã nguồn và chạy lại

Script `process_orders.py` tái tạo ba tệp CSV/JSON trên bằng thư viện chuẩn
Python:

```powershell
python process_orders.py
```

Mặc định script đọc `orders.csv` và ghi kết quả vào thư mục hiện tại. Có thể chỉ
định rõ đầu vào và thư mục kết quả:

```powershell
python process_orders.py orders.csv --output-dir output
```

Chạy kiểm thử tự động:

```powershell
python -m unittest discover -s tests -v
```

## Sai sót trong report.txt

1. `50` là số bản ghi đầu vào, không phải số đơn hợp lệ. Sau khi áp dụng quy tắc,
   chỉ còn 20 đơn.
2. Tổng `20.600.142 VND` là tổng các giá trị số trong cột `amount` trước khi lọc
   trạng thái, bản sao và dữ liệu không hợp lệ; phép cộng đó cũng không quy đổi
   USD sang VND. Tổng doanh thu hợp lệ theo yêu cầu là **8.796.100 VND**.
3. Kết luận khách hàng doanh thu cao nhất cũng có lợi nhuận cao nhất không có căn
   cứ: chưa có dữ liệu giá vốn và chi phí.
4. Đề xuất dồn toàn bộ ngân sách ưu đãi cho một khách hàng cũng không được chứng
   minh bởi doanh thu quá khứ. Doanh thu lịch sử không cho biết khách hàng sẽ
   phản ứng ra sao với ưu đãi hoặc ưu đãi có tạo thêm lợi nhuận hay không.

## Cách phân loại và quy đổi

Xét từng dòng theo đúng thứ tự trong CSV. Giữ lần xuất hiện đầu tiên của mỗi
`order_id`; với những dòng còn lại, áp dụng thứ tự lý do: trùng, trạng thái khác
`COMPLETED`, thiếu amount, amount âm, rồi currency không hỗ trợ. Không tự điền
amount bị thiếu. Amount bằng 0 là hợp lệ.

VND được giữ nguyên; USD được nhân với 24.100. Ví dụ, đơn `O006` có giá trị
21 USD nên doanh thu là 506.100 VND. Đơn `O030` có amount bằng 0 được giữ lại
với doanh thu 0 VND. Các dòng bị loại không được cộng vào doanh thu.

## Dữ liệu cần thêm

Để tính lợi nhuận, cần giá vốn/chi phí sản phẩm và chi phí biến đổi liên quan
đến từng đơn (ví dụ giao hàng, thanh toán, hoàn trả). Để quyết định phân bổ
ngân sách ưu đãi, cần thêm mục tiêu và giới hạn ngân sách, biên lợi nhuận,
lịch sử chi phí/hiển thị chiến dịch, tỷ lệ chuyển đổi có đối chứng, mức tăng
doanh thu hoặc lợi nhuận do ưu đãi tạo ra, và thông tin về điều kiện áp dụng.
Doanh thu hiện tại chỉ hỗ trợ xếp hạng doanh thu, không đủ để tối ưu ngân sách.

## Đối chiếu kết quả

1. Kiểm tra 50 bản ghi nguồn được chia thành 20 dòng trong `clean.csv` và 30 dòng
   trong `excluded.csv`.
2. Đếm theo `reason` trong `excluded.csv`: 22 `STATUS`, 5 `DUPLICATE`, và mỗi
   loại `MISSING_AMOUNT`, `NEGATIVE_AMOUNT`, `CURRENCY` có 1 dòng; tổng cộng 30.
3. Đối chiếu số dòng của `excluded.csv` với số dòng CSV gốc, tính cả header.
   Cột `row` dùng số dòng vật lý của CSV, header là dòng 1.
4. Cộng `revenue_vnd` trong `clean.csv`, phải bằng `summary.json`:
   `valid_orders = 20`, `revenue_vnd = 8796100`.
5. Cộng các giá trị trong `revenue_by_customer`; tổng phải bằng 8.796.100 VND.
   C02 có 1.890.000 VND, cao nhất.
