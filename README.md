# Smart Logistics - Freight & Routing API

Smart Logistics REST API cung cấp hệ thống tính toán cước phí và khối lượng quy đổi (DIM Weight) tối ưu cho vận tải B2B.

## Cài đặt Local Siêu Tốc

**1. Clone dự án & kích hoạt môi trường ảo**
```bash
python -m venv venv
source venv/bin/activate  # (Trên Windows: venv\Scripts\activate)
```

**2. Cài đặt thư viện**
```bash
pip install -r requirements.txt
```

**3. Khởi tạo dữ liệu mẫu (Mock Data B2B)**
```bash
python -m app.utils.seed_data
```

**4. Khởi động Server**
```bash
python run.py
```
Server sẽ chạy tại: `http://localhost:5001`
