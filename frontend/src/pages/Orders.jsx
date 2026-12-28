import { useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { money, PAYMENT_LABEL, STATUS_LABEL } from '../format'
import { startPayment } from '../payment'
import ProductImage from '../components/ProductImage'

export default function Orders() {
  const [orders, setOrders] = useState(null) // null while loading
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
      <h1>Đơn hàng của tôi</h1>
      {params.get('paid') && <p className="success">Thanh toán đơn #{params.get('paid')} thành công. Trạng thái sẽ cập nhật sau vài giây — tải lại trang nếu chưa thấy.</p>}
      {params.get('failed') && <p className="error">Thanh toán đơn #{params.get('failed')} chưa thành công. Bạn có thể thử lại.</p>}
      {error && <p className="error">{error}</p>}
      {!orders && !error && <p className="muted" role="status">Đang tải đơn hàng...</p>}
      {orders?.length === 0 && (
        <div className="empty">
          <h2>Bạn chưa có đơn hàng nào</h2>
          <Link to="/" className="btn">Xem sản phẩm</Link>
        </div>
      )}
      {orders?.map((o) => (
        <div key={o.id} className="panel order">
          <div className="order-head">
            <strong>Đơn #{o.id}</strong>
            <span className={`badge ${o.status}`}>{STATUS_LABEL[o.status]}</span>
            <span className="muted small">{new Date(o.created_at).toLocaleString('vi-VN')}</span>
          </div>
          <ul className="order-items">
            {o.items.map((i) => (
              <li key={i.product_id}>
                <ProductImage product={i.product} />
                <Link to={`/products/${i.product_id}`}>{i.product.name}</Link>
                <span className="muted">× {i.quantity}</span>
                <span>{money(i.unit_price)}</span>
              </li>
            ))}
          </ul>
          <div className="order-foot">
            <span className="muted small">{PAYMENT_LABEL[o.payment_method]}</span>
            <span>Tổng: <strong>{money(o.total)}</strong></span>
            {o.status === 'pending' && <>
              {o.payment_method === 'bank_transfer' && <button onClick={() => pay(o.id)}>Thanh toán</button>}
              <button className="btn-link danger" onClick={() => cancel(o.id)}>Hủy đơn</button>
            </>}
          </div>
        </div>
      ))}
    </>
  )
}
