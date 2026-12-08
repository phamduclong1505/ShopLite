# Deploy ShopLite lên Render (có tên miền + HTTPS)

## 1. Tạo dịch vụ
1. Đăng nhập https://render.com bằng GitHub.
2. **New → Blueprint** → chọn repo `ShopLite`. Render đọc `render.yaml` và tạo:
   - `shoplite-db` (PostgreSQL), `shoplite-api` (backend Docker), `shoplite-web` (frontend tĩnh).
3. Điền các biến `sync: false` khi được hỏi (có thể để trống, điền sau):
   - `FRONTEND_URL` = `https://shoplite-web.onrender.com` (hoặc tên miền riêng)
   - `CORS_ORIGINS` = `["https://shoplite-web.onrender.com"]`
4. Nếu URL API khác `shoplite-api.onrender.com`, sửa `destination` trong `render.yaml` rồi push lại.

Khi khởi động, backend tự chạy `alembic upgrade head` và `seed.py`.
> Gói free: API "ngủ" sau 15 phút không dùng (lần đầu mở chậm ~30s); DB free có hạn dùng — xem trang giá của Render.

## 2. Tên miền riêng + HTTPS
1. Mua tên miền (Namecheap, Cloudflare, Tenten, PA Việt Nam…).
2. Render → `shoplite-web` → **Settings → Custom Domains → Add** `shop.tenmien.com`.
3. Tại nhà cung cấp tên miền, thêm bản ghi **CNAME** `shop` → `shoplite-web.onrender.com` (Render hiển thị giá trị chính xác).
4. Render tự cấp chứng chỉ **HTTPS (Let's Encrypt)** sau khi DNS trỏ đúng.
5. Cập nhật `FRONTEND_URL` và `CORS_ORIGINS` của `shoplite-api` thành tên miền mới.

## 3. Thanh toán (Việt Nam)
Khách chọn 1 trong 3 cách khi đặt hàng:

| Cách | Luồng | Ai chuyển đơn sang `paid` |
|---|---|---|
| **COD** | Giao hàng, shipper thu tiền | Admin bấm "paid" khi đã thu |
| **Chuyển khoản VietQR** | Trang QR (số tiền + nội dung `SL<mã đơn>` điền sẵn) → app ngân hàng | Webhook **SePay** tự động |
| **VNPay** | Chuyển sang cổng VNPay (ATM/Visa/QR) | **IPN** của VNPay tự động |

### 3a. Chuyển khoản + SePay
1. Mở tài khoản ngân hàng nhận tiền (MB, VCB, TCB, ACB…). `BANK_ID` = tên viết tắt/BIN (danh sách: https://api.vietqr.io/v2/banks), điền `BANK_ACCOUNT_NO`, `BANK_ACCOUNT_NAME` (IN HOA, không dấu).
2. Đăng ký https://sepay.vn → liên kết tài khoản ngân hàng.
3. SePay → **Webhooks → Thêm webhook**:
   - URL: `https://shoplite-api.onrender.com/api/payments/sepay/webhook`
   - Kiểu chứng thực: **API Key** → đặt cùng giá trị vào `SEPAY_API_KEY`.
4. (Tuỳ ngân hàng) Cấu hình "tiền tố mã thanh toán" trên SePay là `SL` để SePay tách mã đơn vào trường `code`.

Backend chỉ xác nhận khi nội dung có `SL<mã đơn>` **và** số tiền ≥ tổng đơn; giao dịch không khớp được ghi log để đối soát tay.
Mã QR do https://vietqr.io tạo (miễn phí), quét được bằng mọi app ngân hàng/ví hỗ trợ VietQR.

### 3b. VNPay (sandbox)
1. Đăng ký merchant test: https://sandbox.vnpayment.vn/devreg/ → nhận `vnp_TmnCode`, `vnp_HashSecret` qua email → điền `VNPAY_TMN_CODE`, `VNPAY_HASH_SECRET`.
2. Đặt `API_URL` = URL public của backend (Return URL = `API_URL/api/payments/vnpay/return`).
3. Gửi VNPay (hoặc cấu hình trong trang merchant) **IPN URL**: `https://shoplite-api.onrender.com/api/payments/vnpay/ipn`.
4. Thẻ test (NCB): `9704198526191432198`, tên `NGUYEN VAN A`, ngày phát hành `07/15`, OTP `123456`.
5. Lên production: đổi `VNPAY_URL` sang `https://pay.vnpay.vn/vpcpay.html` và dùng key thật sau khi ký hợp đồng.

**Chạy local**: VNPay/SePay cần gọi được vào máy bạn → dùng tunnel, ví dụ
`cloudflared tunnel --url http://localhost:8000` hoặc `ngrok http 8000`, rồi dùng URL đó cho `API_URL`, IPN và webhook.

## 3c. Đăng nhập bằng Google
1. Vào https://console.cloud.google.com → tạo project (hoặc chọn project có sẵn).
2. **APIs & Services → OAuth consent screen**: chọn *External*, điền tên app, email hỗ trợ. Scopes mặc định (email, profile, openid) là đủ. Khi còn ở chế độ *Testing*, thêm Gmail của bạn vào **Test users**.
3. **APIs & Services → Credentials → Create credentials → OAuth client ID**, loại **Web application**:
   - **Authorized JavaScript origins**: `http://localhost:5173`, `http://localhost`, và domain thật (vd. `https://shop.tenmien.com`).
   - Không cần Redirect URI (nút Google trả token trực tiếp cho trang).
4. Copy **Client ID** (`....apps.googleusercontent.com`) vào `GOOGLE_CLIENT_ID` của **backend**. Frontend tự lấy qua `/api/auth/providers`, không cần build lại.
5. Không có `GOOGLE_CLIENT_ID` thì nút Google tự ẩn.

Ghi chú: tài khoản Google trùng email với tài khoản đã đăng ký sẽ được **liên kết** (Google đã xác minh email). Tài khoản tạo bằng Google không có mật khẩu; người dùng có thể tạo mật khẩu ở trang Hồ sơ.

## 4. Email (SMTP)
Dùng Gmail: bật xác minh 2 bước → tạo **App Password** → đặt
`SMTP_HOST=smtp.gmail.com`, `SMTP_PORT=587`, `SMTP_USER=<gmail>`, `SMTP_PASSWORD=<app password>`.
Hoặc dịch vụ chuyên dụng: Brevo, Resend, Mailgun (giới hạn gửi cao hơn).
Để trống `SMTP_HOST` thì email chỉ được ghi ra log (tiện khi dev: link đặt lại mật khẩu nằm trong log).

## 5. Log và theo dõi lỗi
- Mỗi request được ghi log: `rid=<id> METHOD /path -> status thời_gian`. Header `X-Request-ID` trả về cho client để tra log.
  Xem log tại Render → `shoplite-api` → **Logs**.
- **Sentry**: tạo project Python/FastAPI tại https://sentry.io, copy DSN vào `SENTRY_DSN`. Lỗi 500 sẽ tự gửi về Sentry kèm stack trace.

## 6. Railway / VPS (thay thế)
- **Railway**: New Project → Deploy from GitHub (thư mục `backend`) + thêm PostgreSQL plugin; `DATABASE_URL` được cấp sẵn (dạng `postgresql://` đã được backend tự chuyển). Frontend deploy tương tự với build `npm run build`.
- **VPS**: `docker compose up -d --build` + Nginx/Caddy làm reverse proxy. Caddy tự lấy HTTPS:
  ```
  shop.tenmien.com {
      handle /api/* { reverse_proxy localhost:8000 }
      handle { root * /srv/shoplite/dist; try_files {path} /index.html; file_server }
  }
  ```
