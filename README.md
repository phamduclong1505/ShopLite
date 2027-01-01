# ShopLite

[![CI](https://github.com/phamduclong1505/ShopLite/actions/workflows/ci.yml/badge.svg)](https://github.com/phamduclong1505/ShopLite/actions/workflows/ci.yml)

Web bán đồ công nghệ full-stack, xây dựng bằng FastAPI và React. Khách hàng tìm sản phẩm, đặt hàng và thanh toán bằng mã VietQR; quản trị viên quản lý sản phẩm và đơn hàng.

## Mục lục

- [Demo](#demo)
- [Tính năng](#tính-năng)
- [Công nghệ](#công-nghệ)
- [Điểm kỹ thuật](#điểm-kỹ-thuật)
- [Cài đặt](#cài-đặt)
- [Cấu hình](#cấu-hình)
- [Test](#test)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Deploy](#deploy)
- [Nguồn ảnh](#nguồn-ảnh)

## Demo

- Web: https://shoplite-web.onrender.com
- Tài liệu API: https://shoplite-api-l09j.onrender.com/docs

| Vai trò | Email | Mật khẩu |
|---|---|---|
| Quản trị | `admin@shoplite.dev` | `admin123` |
| Khách hàng | `user@shoplite.dev` | `user123` |

Máy chủ dùng gói miễn phí nên lần mở đầu có thể chờ khoảng 1 phút. Tài khoản demo là công khai, vui lòng không nhập thông tin cá nhân thật. Khách hàng, đơn hàng và đánh giá có sẵn đều là dữ liệu mẫu, không phải của người thật.

## Tính năng

**Khách hàng**

- Tìm sản phẩm theo tên, lọc theo danh mục, sắp xếp và phân trang
- Thêm vào giỏ không cần đăng nhập, đặt hàng, xem lại đơn và hủy đơn chưa thanh toán
- Thanh toán bằng mã VietQR điền sẵn số tiền và nội dung, đơn tự xác nhận khi tiền về
- Đăng ký bằng email hoặc đăng nhập bằng Google, sửa hồ sơ, đặt lại mật khẩu qua email
- Nhận email xác nhận đơn hàng, đánh giá sản phẩm đã mua

**Quản trị viên**

- Thêm, sửa, xóa sản phẩm, cập nhật giá và tồn kho
- Xem mọi đơn hàng và cập nhật trạng thái

## Công nghệ

| Phần | Công nghệ |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Pydantic 2, Alembic |
| Frontend | React 18, React Router 6, Vite 6 |
| Database | PostgreSQL (Neon), SQLite khi chạy local |
| Dịch vụ ngoài | VietQR, SePay, Google Sign-In, SMTP |
| Test và deploy | pytest, GitHub Actions, Docker, Render |

## Điểm kỹ thuật

- **Không bán quá số lượng:** kiểm tra kho, trừ kho và tạo đơn nằm trong một transaction, có khóa dòng trên PostgreSQL. Hủy đơn thì hàng được cộng lại vào kho.
- **Thanh toán tự động:** webhook SePay được xác thực bằng API key, đối chiếu mã đơn và số tiền, không xử lý lại đơn đã thanh toán.
- **Bảo mật:** mật khẩu băm bằng bcrypt, đăng nhập bằng JWT, quyền quản trị được kiểm tra ở API. Link đặt lại mật khẩu hết hạn sau 30 phút và chỉ dùng một lần.
- **Kiểm thử:** mỗi lần push, CI chạy migration, test trên cả PostgreSQL và SQLite, rồi build frontend.

## Cài đặt

Yêu cầu: Python 3.12, Node.js 22. Mặc định app dùng SQLite, không cần cài database hay tạo file `.env`.

```bash
git clone https://github.com/phamduclong1505/ShopLite.git
cd ShopLite
```

**1. Chạy API**

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head          # tạo bảng
python seed.py                # tạo dữ liệu mẫu (sản phẩm, đơn hàng, đánh giá)
uvicorn app.main:app --reload
```

**2. Chạy frontend** trong một cửa sổ khác, từ thư mục `ShopLite`

```bash
cd frontend
npm install
npm run dev
```

Mở http://localhost:5173. Tài liệu API nằm ở http://localhost:8000/docs.

Nếu có Docker, có thể thay hai bước trên bằng `docker compose up --build`.

## Cấu hình

Copy `backend/.env.example` thành `backend/.env` rồi sửa các giá trị cần dùng. Để tiếp tục dùng SQLite, xóa dòng `DATABASE_URL`.

| Biến | Mục đích |
|---|---|
| `DATABASE_URL` | Kết nối database |
| `SECRET_KEY` | Khóa ký token, bắt buộc đổi khi deploy |
| `FRONTEND_URL`, `CORS_ORIGINS` | Domain của frontend |
| `BANK_ID`, `BANK_ACCOUNT_NO`, `BANK_ACCOUNT_NAME` | Tài khoản nhận tiền, dùng để tạo mã VietQR |
| `SEPAY_API_KEY` | Xác thực webhook thanh toán |
| `GOOGLE_CLIENT_ID` | Đăng nhập bằng Google |
| `SMTP_*` | Gửi email; không đặt thì email chỉ ghi ra log |
| `SENTRY_DSN` | Theo dõi lỗi (tùy chọn) |

## Test

Chạy trong môi trường ảo của backend:

```bash
cd backend
pytest -q
```

Test xóa và tạo lại toàn bộ bảng, nên đừng chạy khi biến môi trường `DATABASE_URL` trỏ tới database thật.

## Cấu trúc thư mục

```
backend/
  app/
    routers/       các API: auth, products, reviews, orders, payments
    models.py      bảng dữ liệu
    schemas.py     kiểm tra dữ liệu vào/ra
    security.py    mật khẩu và token
  migrations/      lịch sử thay đổi database
  tests/
  seed.py          dữ liệu mẫu
frontend/
  public/images/   ảnh sản phẩm
  src/
    pages/         các trang
    components/    thành phần dùng chung
    context/       trạng thái đăng nhập và giỏ hàng
    api.js         gọi API
render.yaml        cấu hình deploy
docker-compose.yml
```

## Deploy

1. Tạo database trên [Neon](https://neon.tech) và copy chuỗi kết nối trực tiếp (host không có `-pooler`).
2. Trên Render, chọn **New → Blueprint**, chọn repo này và điền các biến ở phần [Cấu hình](#cấu-hình).
3. Nếu API có URL khác, sửa địa chỉ trong mục `routes` của [`render.yaml`](render.yaml).
4. Trên SePay, tạo webhook tới `https://<domain-api>/api/payments/sepay/webhook`, xác thực bằng API Key trùng với `SEPAY_API_KEY`.

API tự chạy migration và tạo dữ liệu mẫu khi khởi động. Trước khi dùng thật, hãy đổi mật khẩu hai tài khoản demo và bỏ chúng khỏi trang đăng nhập.

## Nguồn ảnh

Ảnh sản phẩm chỉ minh họa. Tác giả và giấy phép của từng ảnh nằm trong [CREDITS.txt](frontend/public/images/products/CREDITS.txt).
