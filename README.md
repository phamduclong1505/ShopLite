# ShopLite

Web bán đồ công nghệ: khách tìm sản phẩm, đặt hàng và thanh toán bằng mã VietQR; người quản trị quản lý sản phẩm và đơn hàng.

**Demo:** https://shoplite-web.onrender.com (lần mở đầu có thể chờ khoảng 1 phút để máy chủ khởi động)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Quản trị | `admin@shoplite.dev` | `admin123` |
| Khách hàng | `user@shoplite.dev` | `user123` |

Tài khoản demo là công khai, vui lòng không nhập thông tin cá nhân thật.

## Tính năng

- Tìm kiếm, lọc theo danh mục, sắp xếp và phân trang sản phẩm
- Giỏ hàng, đặt hàng, theo dõi và hủy đơn
- Tự trừ tồn kho khi đặt, hoàn lại khi hủy, không bán quá số lượng
- Thanh toán chuyển khoản qua VietQR, tự xác nhận bằng webhook SePay
- Đăng nhập bằng email hoặc Google, quản lý hồ sơ, đặt lại mật khẩu qua email
- Email xác nhận đơn hàng; đánh giá sản phẩm dành cho người đã mua
- Trang quản trị có phân quyền: thêm, sửa, xóa sản phẩm và cập nhật trạng thái đơn
- Giao diện dùng được trên cả máy tính và điện thoại

## Công nghệ

- **Backend:** Python, FastAPI, SQLAlchemy, Alembic, JWT
- **Frontend:** React, React Router, Vite
- **Database:** PostgreSQL (Neon), SQLite khi chạy local
- **Test và deploy:** pytest, GitHub Actions, Docker, Render

## Chạy thử

Cần Python 3.12 và Node.js 22.

Cửa sổ 1:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

Cửa sổ 2, mở từ thư mục gốc:

```bash
cd frontend
npm install
npm run dev
```

Mở http://localhost:5173. Tài liệu API nằm ở http://localhost:8000/docs. Nếu có Docker, có thể thay các bước trên bằng `docker compose up --build`.

Các biến cấu hình (ngân hàng, SePay, Google, email) nằm trong [`backend/.env.example`](backend/.env.example).

Ảnh sản phẩm chỉ minh họa, [xem nguồn ảnh](frontend/public/images/products/CREDITS.txt).
