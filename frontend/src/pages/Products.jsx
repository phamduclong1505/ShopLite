import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../context/CartContext'
import { money } from '../format'

export default function Products() {
  const [filters, setFilters] = useState({ q: '', category_id: '', sort: 'newest', page: 1 })
  const [data, setData] = useState({ items: [], total: 0, size: 12 })
  const [categories, setCategories] = useState([])
  const [error, setError] = useState('')
  const { add } = useCart()

  useEffect(() => { api.categories().then(setCategories) }, [])
  useEffect(() => {
    const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v !== ''))
    const t = setTimeout(() => api.products(params).then(setData).catch((e) => setError(e.message)), 300)
    return () => clearTimeout(t)
  }, [filters])

  const update = (k) => (e) => setFilters({ ...filters, [k]: e.target.value, page: 1 })
  const pages = Math.max(1, Math.ceil(data.total / data.size))

  return (
    <>
      <div className="toolbar">
        <input placeholder="Tìm sản phẩm..." value={filters.q} onChange={update('q')} />
        <select value={filters.category_id} onChange={update('category_id')}>
          <option value="">Tất cả danh mục</option>
          {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        <select value={filters.sort} onChange={update('sort')}>
          <option value="newest">Mới nhất</option>
          <option value="price_asc">Giá tăng dần</option>
          <option value="price_desc">Giá giảm dần</option>
          <option value="name">Tên A-Z</option>
        </select>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="grid">
        {data.items.map((p) => (
          <div key={p.id} className="card">
            <Link to={`/products/${p.id}`}>
              <img src={p.image_url || 'https://placehold.co/400x300'} alt={p.name} />
              <h3>{p.name}</h3>
            </Link>
            <p className="muted">{p.category?.name}</p>
            <p className="price">{money(p.price)}</p>
            <button disabled={p.stock === 0} onClick={() => add(p)}>
              {p.stock === 0 ? 'Hết hàng' : 'Thêm vào giỏ'}
            </button>
          </div>
        ))}
      </div>
      {data.items.length === 0 && <p className="muted">Không có sản phẩm nào.</p>}
      <div className="pager">
        <button disabled={filters.page <= 1} onClick={() => setFilters({ ...filters, page: filters.page - 1 })}>‹</button>
        <span>Trang {filters.page}/{pages}</span>
        <button disabled={filters.page >= pages} onClick={() => setFilters({ ...filters, page: filters.page + 1 })}>›</button>
      </div>
    </>
  )
}
