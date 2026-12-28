# ShopLite

Web bán đồ công nghệ full-stack: tìm sản phẩm, đặt hàng, thanh toán bằng mã VietQR và quản trị đơn hàng. Backend viết bằng FastAPI, frontend bằng React.

**Demo:** https://shoplite-web.onrender.com

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Quản trị | `admin@shoplite.dev` | `admin123` |
| Khách hàng | `user@shoplite.dev` | `user123` |

> API chạy gói miễn phí của Render nên tự ngủ khi không có người dùng. Lần mở đầu tiên có thể mất khoảng 1 phút.
> Tài khoản quản trị là công khai, vì vậy đừng nhập thông tin cá nhân thật khi đặt hàng thử.

## Tính năng

**Khách hàng**
- Tìm sản phẩm theo tên, lọc theo danh mục, sắp xếp và phân trang phía server
- Giỏ hàng lưu trên trình duyệt; đặt hàng, theo dõi và hủy đơn
- Thanh toán chuyển khoản qua mã VietQR, đơn tự chuyển sang "Đã thanh toán" nhờ webhook SePay
- Đánh giá 1-5 sao, chỉ dành cho người đã mua, mỗi sản phẩm một lần
- Đăng nhập bằng email hoặc Google, đổi mật khẩu, đặt lại mật khẩu qua email

**Quản trị**
- Thêm, sửa, xóa sản phẩm
- Xem mọi đơn hàng và cập nhật trạng thái; hủy đơn thì hoàn lại tồn kho

**Kỹ thuật**
- Kiểm tra và trừ tồn kho trong một transaction, khóa dòng trên PostgreSQL để không bán quá số lượng
- Xác thực JWT, mật khẩu băm bằng bcrypt, link đặt lại mật khẩu chỉ dùng được một lần
- Alembic quản lý cấu trúc bảng, GitHub Actions chạy test trên cả PostgreSQL và SQLite

## Công nghệ

| Phần | Công nghệ |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic, pytest |
| Frontend | React 18, React Router 6, Vite 6 |
| Database | PostgreSQL (Neon) khi deploy, SQLite khi chạy local |
| Hạ tầng | Render, Docker, GitHub Actions, Sentry (tùy chọn) |

## Chạy local

Cần Python 3.12 và Node.js 22. Không cần cài PostgreSQL hay tạo file `.env`: mặc định app dùng SQLite.

**Cửa sổ 1: API**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python seed.py
uvicorn app.main:app --reload
```

Trên Linux/macOS, thay dòng thứ ba bằng `source .venv/bin/activate`.

**Cửa sổ 2: frontend** (mở từ thư mục gốc của dự án)

```bash
cd frontend
npm install
npm run dev
```

- Web: http://localhost:5173
- Tài liệu API (Swagger): http://localhost:8000/docs

### Chạy bằng Docker

```bash
docker compose up --build
```

Lệnh này chạy cả PostgreSQL, API và frontend, tự tạo bảng và dữ liệu mẫu. Địa chỉ giống như trên.

## Cấu hình

Khi cần đổi cấu hình, copy `backend/.env.example` thành `backend/.env` rồi sửa. File mẫu trỏ tới PostgreSQL ở `localhost:5432`; muốn tiếp tục dùng SQLite thì xóa dòng `DATABASE_URL`.

| Biến | Dùng để | Nếu không đặt |
|---|---|---|
| `DATABASE_URL` | Kết nối database | Dùng SQLite `shoplite.db` |
| `SECRET_KEY` | Ký token đăng nhập | Dùng khóa mặc định, **không an toàn khi deploy** |
| `FRONTEND_URL` | Tạo link trong email | `http://localhost:5173` |
| `CORS_ORIGINS` | Các domain được gọi thẳng API, dạng JSON | `["http://localhost:5173"]` |
| `BANK_ID`, `BANK_ACCOUNT_NO`, `BANK_ACCOUNT_NAME` | Tạo mã VietQR | Trang thanh toán báo lỗi |
| `SEPAY_API_KEY` | Xác thực webhook SePay | Đơn không tự xác nhận thanh toán |
| `GOOGLE_CLIENT_ID` | Đăng nhập bằng Google | Ẩn nút Google |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | Gửi email | Thiếu `SMTP_HOST` thì email chỉ ghi ra log |
| `SENTRY_DSN` | Theo dõi lỗi | Tắt Sentry |

## Test

```bash
cd backend
pytest -q
```

Chạy trong môi trường ảo đã cài ở trên. Test dùng file `test.db` riêng, trừ khi bạn đặt biến môi trường `DATABASE_URL`. Đừng đặt biến này trỏ tới database thật, vì **test xóa toàn bộ bảng**.

## Thay đổi cấu trúc bảng

Sửa `backend/app/models.py`, rồi chạy trong `backend/`:

```bash
alembic revision --autogenerate -m "mo ta thay doi"
alembic upgrade head
```

Đọc lại file vừa sinh ra trong `migrations/versions/` trước khi chạy lệnh thứ hai.

## Deploy

App chạy trên Render theo cấu hình trong [`render.yaml`](render.yaml), database đặt trên Neon.

1. Tạo project trên [Neon](https://neon.tech) cùng khu vực với API, copy chuỗi kết nối trực tiếp (host không có `-pooler`).
2. Trên Render, chọn **New → Blueprint** và chọn repo này. Điền `DATABASE_URL` cùng các biến ở phần [Cấu hình](#cấu-hình). `SECRET_KEY` được tạo tự động.
3. Nếu Render cấp cho API một URL khác, sửa địa chỉ trong mục `routes` của `render.yaml`.
4. Đặt `FRONTEND_URL` và `CORS_ORIGINS` theo domain của frontend.
5. Trên SePay, tạo webhook tới `https://<domain-api>/api/payments/sepay/webhook`, chọn xác thực bằng API Key và dùng cùng giá trị với `SEPAY_API_KEY`.

Mỗi lần khởi động, API tự chạy migration và `seed.py`. Trên database trống, `seed.py` tạo hai tài khoản demo ở đầu trang. **Trước khi bán hàng thật**, hãy đổi mật khẩu hai tài khoản đó và bỏ chúng khỏi trang đăng nhập (`frontend/src/pages/Login.jsx`).

## Cấu trúc thư mục

```
backend/
  app/
    main.py          khởi tạo app, CORS, router
    models.py        User, Category, Product, Order, OrderItem, Review
    schemas.py       kiểm tra dữ liệu vào/ra
    security.py      bcrypt và JWT
    deps.py          lấy người dùng hiện tại, kiểm tra quyền admin
    emailer.py       gửi email
    routers/         auth, products, reviews, orders, payments
  migrations/        lịch sử thay đổi bảng (Alembic)
  tests/
  seed.py            dữ liệu mẫu
frontend/
  public/images/     ảnh sản phẩm
  src/
    api.js           gọi API, gắn token
    context/         đăng nhập, giỏ hàng
    components/      thanh điều hướng, ảnh sản phẩm, hiệu ứng chờ...
    pages/           mỗi file một trang
docker-compose.yml
render.yaml
```

## Nguồn ảnh

Ảnh sản phẩm chỉ minh họa cho loại hàng. Tác giả và giấy phép của từng ảnh nằm trong [CREDITS.txt](frontend/public/images/products/CREDITS.txt).
