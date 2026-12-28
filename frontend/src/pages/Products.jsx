import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api } from '../api'
import { useCart } from '../context/CartContext'
import { categoryName, money } from '../format'
import Icon from '../components/Icon'
import ProductImage from '../components/ProductImage'
import { ProductGridSkeleton } from '../components/Skeleton'

function Card({ p, onAdd }) {
  return (
    <article className="card">
      <Link to={`/products/${p.id}`} className="card-link">
        <ProductImage product={p} />
        <div className="card-body">
          <p className="muted small">{categoryName(p.category)}</p>
          <h3>{p.name}</h3>
          {p.stock > 0 && p.stock <= 5 && <p className="low small">Chỉ còn {p.stock} sản phẩm</p>}
        </div>
      </Link>
      <div className="card-foot">
        <p className="price">{money(p.price)}</p>
        {p.stock === 0
          ? <span className="muted small">Hết hàng</span>
          : <button className="icon-btn" aria-label={`Thêm ${p.name} vào giỏ`} title="Thêm vào giỏ" onClick={() => onAdd(p)}><Icon name="plus" /></button>}
      </div>
    </article>
  )
}

export default function Products() {
  const [params, setParams] = useSearchParams() // filters live in the URL: shareable, and Back works
  const q = params.get('q') || ''
  const categoryId = params.get('category') || ''
  const sort = params.get('sort') || 'newest'
  const page = Math.max(1, parseInt(params.get('page'), 10) || 1)

  const [data, setData] = useState(null) // null until the first response
  const [loading, setLoading] = useState(true)
  const [slow, setSlow] = useState(false)
  const [categories, setCategories] = useState([])
  const [error, setError] = useState('')
  const { add } = useCart()

  useEffect(() => { api.categories().then(setCategories).catch(() => {}) }, [])
  useEffect(() => {
    let current = true // ignore answers to outdated filters
    setLoading(true)
    setError('')
    api.products({ sort, page, ...(q && { q }), ...(categoryId && { category_id: categoryId }) })
      .then((d) => { if (current) setData(d) })
      .catch((e) => { if (current) setError(e.message) })
      .finally(() => { if (current) setLoading(false) })
    return () => { current = false }
  }, [q, categoryId, sort, page])
  useEffect(() => { // the free API sleeps when idle: explain long waits
    setSlow(false)
    if (!loading) return
    const t = setTimeout(() => setSlow(true), 5000)
    return () => clearTimeout(t)
  }, [loading])

  const update = (changes) => {
    const next = new URLSearchParams(params)
    next.delete('page')
    for (const [k, v] of Object.entries(changes)) v ? next.set(k, v) : next.delete(k)
    setParams(next)
  }
  const goTo = (n) => { update({ page: n > 1 ? String(n) : '' }); window.scrollTo(0, 0) }
  const pages = data ? Math.max(1, Math.ceil(data.total / data.size)) : 1
  const category = categories.find((c) => String(c.id) === categoryId)
  const title = q ? `Kết quả cho “${q}”` : category ? categoryName(category) : 'Tất cả sản phẩm'

  return (
    <>
      {!q && !categoryId && page === 1 && (
        <section className="hero">
          <h1>Đồ công nghệ cho công việc và giải trí</h1>
          <p>Đặt hàng trực tuyến, quét mã VietQR để thanh toán và theo dõi đơn ngay trên web.</p>
        </section>
      )}
      <div className="chips" role="group" aria-label="Danh mục">
        <button className="chip" aria-pressed={!categoryId} onClick={() => update({ category: '' })}>Tất cả</button>
        {categories.map((c) => (
          <button key={c.id} className="chip" aria-pressed={String(c.id) === categoryId} onClick={() => update({ category: String(c.id) })}>{categoryName(c)}</button>
        ))}
      </div>
      <div className="list-head">
        <h2>{title} {data && !loading && <span className="muted count">{data.total} sản phẩm</span>}</h2>
        <select aria-label="Sắp xếp" value={sort} onChange={(e) => update({ sort: e.target.value === 'newest' ? '' : e.target.value })}>
          <option value="newest">Mới nhất</option>
          <option value="price_asc">Giá tăng dần</option>
          <option value="price_desc">Giá giảm dần</option>
          <option value="name">Tên A-Z</option>
        </select>
      </div>
      {error && <p className="error">{error}</p>}
      <p className="muted" role="status">{slow && 'Máy chủ đang khởi động, có thể mất khoảng 1 phút...'}</p>
      {!data && loading && <ProductGridSkeleton />}
      {data && !error && (
        <div className={loading ? 'grid is-loading' : 'grid'} aria-busy={loading}>
          {data.items.map((p) => <Card key={p.id} p={p} onAdd={add} />)}
        </div>
      )}
      {!loading && !error && data?.items.length === 0 && (
        <div className="empty">
          <h3>Không tìm thấy sản phẩm nào</h3>
          <p className="muted">Thử từ khóa ngắn hơn hoặc xem tất cả sản phẩm.</p>
          <Link to="/" className="btn">Xem tất cả sản phẩm</Link>
        </div>
      )}
      {pages > 1 && !error && (
        <nav className="pager" aria-label="Phân trang">
          <button disabled={page <= 1} onClick={() => goTo(page - 1)}>Trước</button>
          {Array.from({ length: pages }, (_, i) => i + 1)
            .filter((n) => n === 1 || n === pages || Math.abs(n - page) <= 1)
            .map((n, i, shown) => (
              <span key={n} className="pager-item">
                {i > 0 && n - shown[i - 1] > 1 && <span className="muted">…</span>}
                <button aria-current={n === page ? 'page' : undefined} aria-label={`Trang ${n}`} onClick={() => goTo(n)}>{n}</button>
              </span>
            ))}
          <button disabled={page >= pages} onClick={() => goTo(page + 1)}>Sau</button>
        </nav>
      )}
    </>
  )
}
