import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../context/CartContext'
import { money } from '../format'
import Reviews from '../components/Reviews'

export default function ProductDetail() {
  const { id } = useParams()
  const [p, setP] = useState(null)
  const [qty, setQty] = useState(1)
  const [error, setError] = useState('')
  const { add } = useCart()

  useEffect(() => { api.product(id).then(setP).catch((e) => setError(e.message)) }, [id])
  if (error) return <p className="error">{error}</p>
  if (!p) return <p>Đang tải...</p>

  return (
    <>
    <div className="detail">
      <img src={p.image_url || 'https://placehold.co/400x300'} alt={p.name} />
      <div>
        <h2>{p.name}</h2>
        <p className="muted">{p.category?.name}</p>
        <p className="price">{money(p.price)}</p>
        <p>{p.description}</p>
        <p>Còn lại: {p.stock}</p>
        <input type="number" min="1" max={p.stock} value={qty} onChange={(e) => setQty(Number(e.target.value))} />
        <button disabled={p.stock === 0} onClick={() => add(p, qty)}>Thêm vào giỏ</button>
      </div>
    </div>
    <Reviews productId={p.id} />
    </>
  )
}
