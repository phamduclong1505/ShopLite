import { useEffect, useState } from 'react'
import { api } from '../api'
import { money } from '../format'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [error, setError] = useState('')
  const load = () => api.myOrders().then(setOrders).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const cancel = async (id) => {
    try { await api.cancelOrder(id); load() } catch (e) { setError(e.message) }
  }

  return (
    <>
      <h2>Đơn hàng của tôi</h2>
      {error && <p className="error">{error}</p>}
      {!orders.length && <p className="muted">Chưa có đơn hàng.</p>}
      {orders.map((o) => (
        <div key={o.id} className="order">
          <div className="order-head">
            <strong>#{o.id}</strong>
            <span className={`badge ${o.status}`}>{o.status}</span>
            <span>{new Date(o.created_at).toLocaleString('vi-VN')}</span>
            <strong>{money(o.total)}</strong>
            {o.status === 'pending' && <button className="btn-link" onClick={() => cancel(o.id)}>Hủy đơn</button>}
          </div>
          <ul>{o.items.map((i) => <li key={i.product_id}>{i.product.name} × {i.quantity} — {money(i.unit_price)}</li>)}</ul>
        </div>
      ))}
    </>
  )
}
