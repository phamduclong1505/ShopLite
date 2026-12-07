import { Link, NavLink } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const { count } = useCart()
  return (
    <nav className="nav">
      <Link to="/" className="brand">ShopLite</Link>
      <div className="nav-links">
        <NavLink to="/">Sản phẩm</NavLink>
        <NavLink to="/cart">Giỏ hàng ({count})</NavLink>
        {user && <NavLink to="/orders">Đơn hàng</NavLink>}
        {user?.role === 'admin' && <NavLink to="/admin">Quản trị</NavLink>}
        {user ? (
          <>
            <span className="muted">Xin chào, {user.full_name}</span>
            <button className="btn-link" onClick={logout}>Đăng xuất</button>
          </>
        ) : (
          <NavLink to="/login">Đăng nhập</NavLink>
        )}
      </div>
    </nav>
  )
}
