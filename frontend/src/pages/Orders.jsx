import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { money, PAYMENT_LABEL, STATUS_LABEL } from '../format'
import { startPayment } from '../payment'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [error, setError] = useState('')
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const load = () => api.myOrders().then(setOrders).catch((e) => setError(e.message))
  useEffect(() => { load() }, [])

  const pay = async (id) => {
    try {
      const next = await startPayment(orders.find((o) => o.id === id))
      if (next && next !== '/orders') navigate(next)
    } catch (e) { setError(e.message) }
  }

  const cancel = async (id) => {
    try { await api.cancelOrder(id); load() } catch (e) { setError(e.message) }
  }

  return (
    <>
      <h2>Đơn hàng của tôi</h2>
      {params.get('paid') && <p className="success">Thanh toán đơn #{params.get('paid')} thành công. Trạng thái sẽ cập nhật sau vài giây — tải lại trang nếu chưa thấy.</p>}
      {params.get('failed') && <p className="error">Thanh toán đơn #{params.get('failed')} chưa thành công. Bạn có thể thử lại.</p>}
      {error && <p className="error">{error}</p>}
      {!orders.length && <p className="muted">Chưa có đơn hàng.</p>}
      {orders.map((o) => (
        <div key={o.id} className="order">
          <div className="order-head">
            <strong>#{o.id}</strong>
            <span className={`badge ${o.status}`}>{STATUS_LABEL[o.status]}</span>
            <span>{new Date(o.created_at).toLocaleString('vi-VN')}</span>
            <strong>{money(o.total)}</strong>
            <span className="muted">{PAYMENT_LABEL[o.payment_method]}</span>
            {o.status === 'pending' && <>
              {o.payment_method === 'bank_transfer' && <button onClick={() => pay(o.id)}>Thanh toán</button>}
              <button className="btn-link" onClick={() => cancel(o.id)}>Hủy đơn</button>
            </>}
          </div>
          <ul>{o.items.map((i) => <li key={i.product_id}>{i.product.name} × {i.quantity} — {money(i.unit_price)}</li>)}</ul>
        </div>
      ))}
    </>
  )
}
