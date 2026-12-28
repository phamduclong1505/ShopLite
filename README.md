# ShopLite

Web bán đồ công nghệ: khách tìm sản phẩm, đặt hàng và thanh toán bằng mã VietQR; người quản trị quản lý sản phẩm và đơn hàng.

**Demo:** https://shoplite-web.onrender.com (lần mở đầu có thể chờ khoảng 1 phút để máy chủ khởi động)

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Quản trị | `admin@shoplite.dev` | `admin123` |
| Khách hàng | `user@shoplite.dev` | `user123` |

Tài khoản demo là công khai, vui lòng không nhập thông tin cá nhân thật.

## Tính năng

### Dành cho khách hàng

- **Tìm sản phẩm:** tìm theo tên, lọc theo danh mục (laptop, điện thoại, phụ kiện...), sắp xếp theo giá, tên hoặc hàng mới nhất.
- **Giỏ hàng:** thêm sản phẩm và đổi số lượng mà không cần đăng nhập. Giỏ được lưu trên trình duyệt, đóng trang mở lại vẫn còn.
- **Đặt hàng:** đăng nhập, nhập địa chỉ giao hàng rồi đặt. Khách xem lại được các đơn đã đặt và hủy đơn khi chưa thanh toán.
- **Thanh toán bằng mã QR:** mỗi đơn có một mã VietQR điền sẵn số tiền và nội dung chuyển khoản. Khi tiền vào tài khoản, dịch vụ SePay báo về và đơn tự chuyển sang "Đã thanh toán", không cần người kiểm tra.
- **Tài khoản:** đăng ký bằng email hoặc đăng nhập bằng Google, đổi họ tên và mật khẩu. Quên mật khẩu thì nhận link đặt lại qua email, link hết hạn sau 30 phút và chỉ dùng được một lần.
- **Email xác nhận:** sau khi đặt hàng, khách nhận email ghi các món đã mua, tổng tiền và cách thanh toán.
- **Đánh giá:** chấm 1-5 sao kèm nhận xét. Chỉ người đã đặt mua sản phẩm mới đánh giá được, mỗi sản phẩm một lần.

### Dành cho quản trị

- **Quản lý sản phẩm:** thêm, sửa, xóa sản phẩm, cập nhật giá và số lượng tồn kho.
- **Quản lý đơn hàng:** xem đơn của mọi khách và chuyển trạng thái: chờ xử lý, đã thanh toán, đã giao, đã hủy.
- **Phân quyền:** chỉ tài khoản quản trị mới dùng được các chức năng này. Quyền được kiểm tra ở máy chủ, không chỉ ẩn nút trên giao diện.

### Tồn kho

Số lượng tự giảm khi khách đặt và tự cộng lại khi đơn bị hủy. Nếu nhiều người cùng đặt món cuối cùng, chỉ một người đặt được, nên shop không bán quá số hàng đang có.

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
