# ShopLite

Web bán đồ công nghệ: khách tìm sản phẩm, đặt hàng và thanh toán bằng mã VietQR; người quản trị quản lý sản phẩm và đơn hàng.

**Demo:** https://shoplite-web.onrender.com (lần mở đầu có thể chờ khoảng 1 phút để máy chủ khởi động)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Quản trị | `admin@shoplite.dev` | `admin123` |
| Khách hàng | `user@shoplite.dev` | `user123` |

Tài khoản demo là công khai, vui lòng không nhập thông tin cá nhân thật.

## Trong app có gì

### Khách hàng làm được

- Tìm sản phẩm theo tên, lọc theo danh mục, sắp xếp theo giá, tên hoặc hàng mới
- Thêm vào giỏ không cần đăng nhập, đặt hàng, xem lại đơn và hủy đơn chưa thanh toán
- Quét mã VietQR điền sẵn số tiền và nội dung; đơn tự chuyển sang "Đã thanh toán" khi tiền về
- Đăng ký bằng email hoặc đăng nhập bằng Google, sửa hồ sơ, đặt lại mật khẩu qua email
- Nhận email xác nhận đơn hàng, đánh giá sản phẩm đã mua

### Quản trị viên làm được

- Thêm, sửa, xóa sản phẩm, cập nhật giá và tồn kho
- Xem đơn của mọi khách và cập nhật trạng thái; hủy đơn thì hàng tự cộng lại vào kho

### Bên trong hoạt động thế nào

- **Đặt hàng an toàn:** kiểm tra kho, trừ kho và tạo đơn nằm trong một transaction. PostgreSQL khóa dòng sản phẩm, nên nhiều người đặt cùng lúc cũng không bán quá số lượng.
- **Thanh toán tự động:** webhook SePay được xác thực bằng API key, đối chiếu mã đơn và số tiền. Đơn đã thanh toán không bị xử lý lại khi webhook gửi trùng.
- **Bảo mật tài khoản:** mật khẩu băm bằng bcrypt, đăng nhập bằng JWT, token Google được xác minh ở máy chủ. Link đặt lại mật khẩu hết hạn sau 30 phút và chỉ dùng một lần.
- **Phân quyền:** API kiểm tra quyền quản trị ở từng chức năng, không chỉ ẩn nút trên giao diện.
- **Trải nghiệm người dùng:** giao diện dùng được trên điện thoại, có khung chờ khi tải; bộ lọc lưu trên URL nên chia sẻ được và nút Back hoạt động đúng.
- **Quy trình phát triển:** Alembic quản lý thay đổi database. Mỗi lần push, GitHub Actions kiểm tra migration, chạy test trên PostgreSQL và SQLite, rồi build frontend.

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
