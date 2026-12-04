# Bài 3 — Phiên bản v2

## Thay đổi so với v1

Đầu vào mỗi đơn có thêm `eligible`, là số nguyên từ 0 đến `subtotal` (bao gồm
cả hai đầu mút). Giá trị boolean, chuỗi, null, số thập phân, giá trị âm hoặc lớn
hơn `subtotal` đều trả về `{"id": ..., "error": "INVALID_INPUT"}`.

Ngưỡng áp dụng giảm giá (`eligible > 420.000`), mức giảm 9% làm tròn xuống và
mức trần 70.000 VND đều tính theo `eligible`. Miễn phí giao hàng vẫn xét theo
`subtotal` đầy đủ (`subtotal >= 930.000`); tổng vẫn là
`subtotal - automatic_discount + shipping`. Voucher luôn bằng 0. Đầu ra giữ cùng
cấu trúc với v1 (không thêm `eligible` vào kết quả).

Nói cách khác, phần giảm giá thay vì ở `subtotal` như v1 được chuyển sang `automatic_discount` và tính toán bình thường.

## Hướng dẫn chạy và kết quả thực tế

Chạy các lệnh từ thư mục gốc dự án; không cần cài thêm thư viện.

| Mục đích | Lệnh | Kết quả thực tế đã xác nhận |
|---|---|---|
| Chạy v2 với file mẫu | `python v2\starter.py sample_v2.json` | Trả về 3 đơn: S1 tổng `30000`, S2 tổng `30001`, S3 tổng `449999`; cả ba có giảm giá `0`, voucher `0`, phí giao hàng `30000`. |
| Chạy v2 từ stdin | `Get-Content -Raw sample_v2.json \| python v2\starter.py` | Đã xác nhận với `subtotal=930000`, `shipping=50`, `eligible=0`: giảm giá `0`, phí giao hàng `0`, tổng `930000`. |
| Chạy kiểm thử v2 | `python -m unittest discover -s v2 -v` | **7 kiểm thử đạt**, bao gồm đầu vào `eligible`, tính giảm giá, miễn phí giao hàng, CLI và so sánh tương thích với v1 khi `eligible = subtotal`. |

### Xác nhận tương thích v1

Bộ kiểm thử đối chiếu trực tiếp đầu ra của v1 và v2 cho các giá trị tại ngưỡng,
trên ngưỡng, mức trần giảm giá, miễn phí giao hàng và giới hạn tối đa. Trong mỗi
trường hợp v2 đặt `eligible = subtotal`; kết quả phải bằng chính xác kết quả v1.

### Chạy kiểm thử

```powershell
python -m unittest discover -s v2 -v
```
