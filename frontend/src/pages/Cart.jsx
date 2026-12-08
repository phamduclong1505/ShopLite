import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { money, PAYMENT_LABEL } from '../format'
import { startPayment } from '../payment'

export default function Cart() {
  const { items, setQty, remove, clear, total } = useCart()
  const { user } = useAuth()
  const [address, setAddress] = useState('')
  const [method, setMethod] = useState('cod')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const checkout = async (e) => {
    e.preventDefault()
    if (!user) return navigate('/login', { state: { from: { pathname: '/cart' } } })
    try {
      const order = await api.createOrder({
        shipping_address: address,
        payment_method: method,
        items: items.map((i) => ({ product_id: i.product.id, quantity: i.qty })),
      })
      clear()
      try {
        const next = await startPayment(order)
        if (next) navigate(next)
      } catch (err) {
        // Order exists; the customer can retry payment from the orders page.
        navigate(`/orders?failed=${order.id}`)
      }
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
        <fieldset className="pay-methods">
          <legend>Phương thức thanh toán</legend>
          {Object.entries(PAYMENT_LABEL).map(([value, label]) => (
            <label key={value}>
              <input type="radio" name="pay" value={value} checked={method === value} onChange={() => setMethod(value)} /> {label}
            </label>
          ))}
        </fieldset>
        {error && <p className="error">{error}</p>}
        <button type="submit">{method === 'cod' ? 'Đặt hàng' : 'Đặt hàng & thanh toán'}</button>
      </form>
    </>
  )
}
