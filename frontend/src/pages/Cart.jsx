import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { money } from '../format'
import { startPayment } from '../payment'
import ProductImage from '../components/ProductImage'
import Stepper from '../components/Stepper'

export default function Cart() {
  const { items, setQty, remove, clear, total, count } = useCart()
  const { user } = useAuth()
  const [address, setAddress] = useState('')
  const [error, setError] = useState('')
  const [sending, setSending] = useState(false)
  const navigate = useNavigate()

  const checkout = async (e) => {
    e.preventDefault()
    if (!user) return navigate('/login', { state: { from: { pathname: '/cart' } } })
    setError('')
    setSending(true)
    try {
      const order = await api.createOrder({
        shipping_address: address,
        payment_method: 'bank_transfer',
        items: items.map((i) => ({ product_id: i.product.id, quantity: i.qty })),
      })
      clear()
      navigate(startPayment(order))
    } catch (err) {
      setError(err.message)
      setSending(false)
    }
  }

  if (!items.length) return (
    <div className="empty">
      <h2>Giỏ hàng đang trống</h2>
      <p className="muted">Sản phẩm bạn thêm vào giỏ sẽ hiện ở đây.</p>
      <Link to="/" className="btn">Xem sản phẩm</Link>
    </div>
  )
  return (
    <>
      <h1>Giỏ hàng</h1>
      <div className="cart">
        <ul className="panel cart-items">
          {items.map(({ product: p, qty }) => (
            <li key={p.id}>
              <Link to={`/products/${p.id}`} aria-label={p.name}><ProductImage product={p} /></Link>
              <div className="cart-name">
                <Link to={`/products/${p.id}`}>{p.name}</Link>
                <p className="muted small">{money(p.price)}</p>
              </div>
              <Stepper value={qty} max={p.stock} onChange={(n) => setQty(p.id, n)} label={`Số lượng ${p.name}`} />
              <strong className="cart-sum">{money(p.price * qty)}</strong>
              <button className="btn-link danger" aria-label={`Xóa ${p.name}`} onClick={() => remove(p.id)}>Xóa</button>
            </li>
          ))}
        </ul>
        <form onSubmit={checkout} className="panel form summary">
          <h2>Đơn hàng</h2>
          <div className="row"><span>Số sản phẩm</span><span>{count}</span></div>
          <div className="row total"><span>Tổng cộng</span><strong>{money(total)}</strong></div>
          {user && (
            <label>Địa chỉ giao hàng
              <input autoComplete="street-address" placeholder="Số nhà, đường, phường, tỉnh/thành" value={address} onChange={(e) => setAddress(e.target.value)} required minLength={5} />
            </label>
          )}
          <p className="muted small">Thanh toán bằng chuyển khoản ngân hàng (VietQR).</p>
          {error && <p className="error">{error}</p>}
          <button type="submit" disabled={sending}>{!user ? 'Đăng nhập để đặt hàng' : sending ? 'Đang đặt hàng...' : 'Đặt hàng và thanh toán'}</button>
        </form>
      </div>
    </>
  )
}
