import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../context/CartContext'
import { categoryName, money } from '../format'
import ProductImage from '../components/ProductImage'
import Reviews from '../components/Reviews'
import { ProductDetailSkeleton } from '../components/Skeleton'
import Stepper from '../components/Stepper'

export default function ProductDetail() {
  const { id } = useParams()
  const [p, setP] = useState(null)
  const [qty, setQty] = useState(1)
  const [error, setError] = useState('')
  const { add } = useCart()
  const navigate = useNavigate()

  useEffect(() => { api.product(id).then(setP).catch((e) => setError(e.message)) }, [id])
  if (error) return <p className="error">{error}</p>
  if (!p) return <ProductDetailSkeleton />

  return (
    <>
      <nav className="crumbs" aria-label="Đường dẫn">
        <Link to="/">Sản phẩm</Link>
        {p.category && <><span>/</span><Link to={`/?category=${p.category.id}`}>{categoryName(p.category)}</Link></>}
        <span>/</span><span aria-current="page">{p.name}</span>
      </nav>
      <div className="detail">
        <ProductImage product={p} />
        <div className="detail-info">
          <h1>{p.name}</h1>
          <p className="price">{money(p.price)}</p>
          <p className={p.stock > 0 ? 'success' : 'error'}>{p.stock > 0 ? `Còn ${p.stock} sản phẩm` : 'Hết hàng'}</p>
          {p.description && <p className="description">{p.description}</p>}
          {p.stock > 0 && (
            <>
              <Stepper value={qty} max={p.stock} onChange={setQty} />
              <div className="actions">
                <button className="secondary" onClick={() => add(p, qty)}>Thêm vào giỏ</button>
                <button onClick={() => { add(p, qty, { silent: true }); navigate('/cart') }}>Mua ngay</button>
              </div>
            </>
          )}
        </div>
      </div>
      <Reviews productId={p.id} />
    </>
  )
}
