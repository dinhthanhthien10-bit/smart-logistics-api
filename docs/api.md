# Tài liệu API Chi Tiết

## Endpoint: Estimate Freight Cost

**`POST /api/v1/freight/estimate`**

API tính toán cước phí vận chuyển dựa trên kích thước, khối lượng và khu vực giao hàng. Tự động so sánh Khối lượng thực tế (Actual Weight) và Khối lượng quy đổi (DIM Weight) để chọn ra Chargeable Weight. Trả về danh sách báo giá của các hãng vận tải phù hợp, sắp xếp từ rẻ nhất đến đắt nhất.

### Tham số đầu vào (JSON Payload)

| Trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
|---|---|---|---|
| `weight` | `float` | Có | Khối lượng thực tế của kiện hàng (kg). Phải > 0. |
| `length` | `float` | Có | Chiều dài kiện hàng (cm). Phải > 0. |
| `width` | `float` | Có | Chiều rộng kiện hàng (cm). Phải > 0. |
| `height` | `float` | Có | Chiều cao kiện hàng (cm). Phải > 0. |
| `zone_id` | `int` | Có | ID của khu vực giao hàng (VD: 1 cho Zone A, 2 cho Zone B). Phải > 0. |

---

### Mã lệnh mẫu (Code Snippets)

#### Dùng `curl`
```bash
curl -X POST http://localhost:5001/api/v1/freight/estimate \
  -H "Content-Type: application/json" \
  -d '{"weight": 5.0, "length": 30.0, "width": 20.0, "height": 15.0, "zone_id": 1}'
```

#### Dùng Python `requests`
```python
import requests

url = "http://localhost:5001/api/v1/freight/estimate"
payload = {
    "weight": 5.0,
    "length": 30.0,
    "width": 20.0,
    "height": 15.0,
    "zone_id": 1
}
headers = {"Content-Type": "application/json"}

response = requests.post(url, json=payload, headers=headers)
print(response.json())
```

---

### JSON Response Mẫu

#### 1. Thành công (200 OK)
```json
{
  "quotes": [
    {
      "actual_weight_kg": 5.0,
      "carrier_code": "ECO-002",
      "carrier_name": "Eco Logistics",
      "chargeable_weight_kg": 5.0,
      "cost": 23.62,
      "currency": "USD",
      "dim_weight_kg": 1.8
    },
    {
      "actual_weight_kg": 5.0,
      "carrier_code": "FD-001",
      "carrier_name": "FastDelivery B2B",
      "chargeable_weight_kg": 5.0,
      "cost": 27.0,
      "currency": "USD",
      "dim_weight_kg": 1.8
    }
  ],
  "response_time_ms": 15.99,
  "success": true,
  "zone_id": 1
}
```

#### 2. Lỗi thiếu tham số (400 Bad Request)
```json
{
  "error": {
    "code": "MISSING_PARAMETER",
    "message": "Missing required fields: ['weight']"
  },
  "response_time_ms": 0.85,
  "success": false
}
```
