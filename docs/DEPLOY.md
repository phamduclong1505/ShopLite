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

## 3. Thanh toán Stripe (chế độ test)
1. Tạo tài khoản https://dashboard.stripe.com → bật **Test mode**.
2. **Developers → API keys**: copy `sk_test_...` vào `STRIPE_SECRET_KEY`.
3. **Developers → Webhooks → Add endpoint**:
   - URL: `https://shoplite-api.onrender.com/api/payments/webhook`
   - Event: `checkout.session.completed`
   - Copy **Signing secret** `whsec_...` vào `STRIPE_WEBHOOK_SECRET`.
4. Thẻ test: `4242 4242 4242 4242`, ngày hết hạn bất kỳ trong tương lai, CVC bất kỳ.

**Chạy local:** cài Stripe CLI, rồi
```bash
stripe login
stripe listen --forward-to localhost:8000/api/payments/webhook   # in ra whsec_... -> đặt vào backend/.env
```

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
