# ShopLite — Full-stack E-commerce (FastAPI + React)

Ứng dụng thương mại điện tử: duyệt/tìm kiếm sản phẩm, giỏ hàng, đặt hàng, quản trị sản phẩm & đơn hàng.

## Tính năng
- **Xác thực JWT** (đăng ký/đăng nhập, mật khẩu băm bcrypt), **phân quyền** user/admin
- **Sản phẩm**: tìm kiếm, lọc theo danh mục/giá, sắp xếp, **phân trang** phía server
- **Giỏ hàng** lưu localStorage; **đặt hàng** kiểm tra & trừ tồn kho trong một transaction, hủy đơn hoàn kho
- **Admin**: CRUD sản phẩm, cập nhật trạng thái đơn (pending → paid → shipped / cancelled)
- **Đánh giá sản phẩm** (1–5 sao, chỉ người đã mua, mỗi người 1 lần)
- **Đăng nhập bằng Google** (Google Identity Services, backend xác minh ID token)
- **Hồ sơ**: đổi họ tên, đổi mật khẩu; **quên mật khẩu** qua email (link dùng 1 lần, hết hạn 30 phút)
- **Thanh toán kiểu Việt Nam** (giá VND): COD, chuyển khoản **VietQR** tự xác nhận qua webhook **SePay**, cổng **VNPay** (IPN có kiểm tra chữ ký)
- **Email** xác nhận đơn hàng (SMTP; không cấu hình thì ghi ra log)
- **Alembic** quản lý schema; **log** mỗi request + **Sentry** (tùy chọn); **CI** GitHub Actions; deploy **Render** (`render.yaml`)
- Tài liệu API tự động (Swagger) tại `/docs`, test tự động bằng pytest, chạy bằng Docker Compose

## Công nghệ
Backend: FastAPI, SQLAlchemy 2.0, Pydantic v2, PyJWT, bcrypt, SQLite (đổi sang PostgreSQL qua `DATABASE_URL`), pytest
Frontend: React 18, React Router 6, Context API, Vite

## Chạy local
```bash
# Backend
cd backend
python -m venv .venv && .venv\Scripts\activate   # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env               # rồi sửa giá trị (Linux/Mac: cp)
alembic upgrade head                 # tạo/cập nhật bảng
python seed.py
uvicorn app.main:app --reload        # http://localhost:8000/docs

# Frontend
cd frontend
npm install
npm run dev                          # http://localhost:5173
```
Hoặc: `docker compose up --build`

Tài khoản demo: `admin@shoplite.dev / admin123`, `user@shoplite.dev / user123`

## Thay đổi cấu trúc bảng (Alembic)
```bash
# sửa app/models.py, rồi:
alembic revision --autogenerate -m "mo ta thay doi"   # kiểm tra file sinh ra trong migrations/versions
alembic upgrade head
```
DB cũ tạo bằng `create_all` (trước khi có Alembic): chạy `alembic stamp dc71b1b8d7e8` một lần rồi `alembic upgrade head`.

## Deploy
Xem [docs/DEPLOY.md](docs/DEPLOY.md): Render, tên miền + HTTPS, VNPay/SePay, SMTP, Sentry.

## Test
```bash
cd backend && pytest -q
```

## Cấu trúc
```
backend/app/
  main.py          # khởi tạo app, CORS, router
  models.py        # User, Category, Product, Order, OrderItem
  schemas.py       # Pydantic schemas (validate input/output)
  security.py      # bcrypt + JWT
  deps.py          # dependency: current user, require_admin
  routers/         # auth, products, orders
frontend/src/
  api.js           # client gọi API, gắn Bearer token
  context/         # AuthContext, CartContext
  pages/           # Products, ProductDetail, Cart, Orders, Login, Admin
```
