import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { money } from '../format'
import { startPayment } from '../payment'

export default function Cart() {
  const { items, setQty, remove, clear, total } = useCart()
  const { user } = useAuth()
  const [address, setAddress] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const checkout = async (e) => {
    e.preventDefault()
    if (!user) return navigate('/login', { state: { from: { pathname: '/cart' } } })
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
    }
  }

  if (!items.length) return <p className="muted">Giỏ hàng trống.</p>
  return (
    <>
      <h2>Giỏ hàng</h2>
      <table>
        <thead><tr><th>Sản phẩm</th><th>Đơn giá</th><th>Số lượng</th><th>Thành tiền</th><th /></tr></thead>
        <tbody>
          {items.map(({ product: p, qty }) => (
            <tr key={p.id}>
              <td>{p.name}</td>
              <td>{money(p.price)}</td>
              <td><input type="number" min="0" max={p.stock} value={qty} onChange={(e) => setQty(p.id, Number(e.target.value))} /></td>
              <td>{money(p.price * qty)}</td>
              <td><button className="btn-link" onClick={() => remove(p.id)}>Xóa</button></td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>Tổng cộng: {money(total)}</h3>
      <form onSubmit={checkout} className="form">
        <input placeholder="Địa chỉ giao hàng" value={address} onChange={(e) => setAddress(e.target.value)} required minLength={5} />
        <p className="muted">Thanh toán: chuyển khoản ngân hàng (VietQR)</p>
        {error && <p className="error">{error}</p>}
        <button type="submit">Đặt hàng & thanh toán</button>
      </form>
    </>
  )
}
