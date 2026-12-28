import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div>
          <strong className="brand">ShopLite</strong>
          <p>Laptop, điện thoại và phụ kiện công nghệ.</p>
        </div>
        <nav aria-label="Liên kết cuối trang">
          <Link to="/">Sản phẩm</Link>
          <Link to="/cart">Giỏ hàng</Link>
          <Link to="/orders">Đơn hàng</Link>
          <Link to="/profile">Tài khoản</Link>
        </nav>
        <div>
          <p>Thanh toán bằng chuyển khoản ngân hàng qua mã VietQR.</p>
          <p>Ảnh sản phẩm chỉ minh họa. <a href="/images/products/CREDITS.txt">Nguồn ảnh</a></p>
        </div>
      </div>
    </footer>
  )
}
