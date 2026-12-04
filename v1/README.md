# Bài 2 — Phiên bản v1

Chương trình tính giảm giá tự động và phí giao hàng cho một mảng đơn hàng JSON.
Mỗi đơn phải có `id` dạng chuỗi, `subtotal` và `shipping` là số nguyên từ 0 đến
1.000.000.000. Giá trị boolean không được chấp nhận như số nguyên. Trường bổ sung
bị bỏ qua; voucher luôn bằng 0.

## Hướng dẫn chạy và kết quả thực tế

| Mục đích | Lệnh | Kết quả thực tế đã xác nhận |
|---|---|---|
| Chạy chương trình với file mẫu | `python v1\starter.py sample_v1.json` | Trả về 4 kết quả: S1 tổng `30000`; S2 tổng `30001`; lần đầu S3 tổng `449999`; lần S3 thứ hai trả `{"id":"S3","error":"INVALID_INPUT"}` vì ID phải duy nhất. |
| Chạy chương trình từ stdin | `Get-Content -Raw sample_v1.json \| python v1\starter.py` | Đã xác nhận stdin hoạt động; với đơn `subtotal=930000`, `shipping=50`, chương trình trả giảm giá `70000`, phí giao hàng `0`, tổng `860000`. |
| Chạy toàn bộ file kiểm thử | `python -m unittest discover -s v1 -v` | **9 kiểm thử đạt**, gồm ranh giới số tiền, giảm giá, miễn phí giao hàng, dữ liệu sai, ID trùng, và chạy qua file/stdin. |

Chương trình giữ ID của từng đơn; đơn sai chỉ trả về `id` và
`error: "INVALID_INPUT"`, không ngăn xử lý các đơn còn lại. Voucher luôn bằng 0.

# Lệnh chạy (Root ở folder A01)
## File starter.py:
Nếu dùng file json
py v1/starter.py tenfile.json
Nếu dùng stdin
py v1/starter.py

## File kiểm thử:
python -m unittest discover -s v1 -v

