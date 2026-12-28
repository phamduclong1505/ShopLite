import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate, useSearchParams } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import Icon from './Icon'

function SearchBox() {
  const [params] = useSearchParams()
  const { pathname } = useLocation()
  const navigate = useNavigate()
  const active = pathname === '/' ? params.get('q') || '' : ''
  const [text, setText] = useState(active)
  useEffect(() => setText(active), [active])

  const submit = (e) => {
    e.preventDefault()
    const q = text.trim()
    navigate(q ? `/?${new URLSearchParams({ q })}` : '/')
  }
  return (
    <form className="search" role="search" onSubmit={submit}>
      <input type="search" aria-label="Tìm sản phẩm" placeholder="Tìm sản phẩm..." value={text} onChange={(e) => setText(e.target.value)} />
      <button type="submit" aria-label="Tìm"><Icon name="search" /></button>
    </form>
  )
}

function AccountMenu({ user, logout }) {
  const ref = useRef(null)
  const { pathname } = useLocation()
  const close = () => { if (ref.current) ref.current.open = false }
  useEffect(close, [pathname])
  useEffect(() => {
    const outside = (e) => { if (!ref.current?.contains(e.target)) close() }
    const escape = (e) => { if (e.key === 'Escape') close() }
    document.addEventListener('click', outside)
    document.addEventListener('keydown', escape)
    return () => { document.removeEventListener('click', outside); document.removeEventListener('keydown', escape) }
  }, [])
  return (
    <details className="account" ref={ref}>
      <summary className="nav-item"><Icon name="user" /><span className="nav-label">{user.full_name}</span></summary>
      <div className="account-menu">
        <NavLink to="/profile">Hồ sơ</NavLink>
        <NavLink to="/orders">Đơn hàng</NavLink>
        {user.role === 'admin' && <NavLink to="/admin">Quản trị</NavLink>}
        <button className="btn-link" onClick={logout}>Đăng xuất</button>
      </div>
    </details>
  )
}

export default function Navbar() {
  const { user, loading, logout } = useAuth()
  const { count } = useCart()
  return (
    <header className="nav">
      <div className="nav-inner">
        <Link to="/" className="brand">ShopLite</Link>
        <SearchBox />
        <div className="nav-links">
          {user
            ? <AccountMenu user={user} logout={logout} />
            : !loading && <NavLink to="/login" className="nav-item"><Icon name="user" /><span className="nav-label">Đăng nhập</span></NavLink>}
          <NavLink to="/cart" className="nav-item" aria-label={`Giỏ hàng, ${count} sản phẩm`}>
            <span className="cart-icon"><Icon name="cart" />{count > 0 && <span className="cart-count">{count > 99 ? '99+' : count}</span>}</span>
            <span className="nav-label">Giỏ hàng</span>
          </NavLink>
        </div>
      </div>
    </header>
  )
}
