import { useEffect } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useCart } from '../context/CartContext'
import Icon from './Icon'

/** Confirms "added to cart"; disappears after 3 seconds. */
export default function Toast() {
  const { notice, setNotice } = useCart()
  const { pathname } = useLocation()
  useEffect(() => setNotice(null), [pathname])
  useEffect(() => {
    if (!notice) return
    const t = setTimeout(() => setNotice(null), 3000)
    return () => clearTimeout(t)
  }, [notice])
  return (
    <div className="toast-area" role="status">
      {notice && (
        <div className="toast" key={notice.key}>
          <Icon name="check" />
          <span>Đã thêm {notice.name} vào giỏ</span>
          <Link to="/cart" onClick={() => setNotice(null)}>Xem giỏ</Link>
        </div>
      )}
    </div>
  )
}
