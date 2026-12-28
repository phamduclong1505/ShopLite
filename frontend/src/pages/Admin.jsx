import { useEffect, useState } from 'react'
import { api } from '../api'
import { categoryName, money, STATUS_LABEL } from '../format'

const empty = { name: '', description: '', price: '', stock: '', image_url: '', category_id: '' }
const STATUSES = ['pending', 'paid', 'shipped', 'cancelled']

export default function Admin() {
  const [tab, setTab] = useState('products')
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [orders, setOrders] = useState([])
  const [form, setForm] = useState(empty)
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')

  const load = () => {
    api.products({ size: 100 }).then((d) => setProducts(d.items))
    api.allOrders().then(setOrders)
  }
  useEffect(() => { load(); api.categories().then(setCategories) }, [])

  const guard = (fn) => async (...args) => {
    setError('')
    try { await fn(...args); load() } catch (e) { setError(e.message) }
  }

  const save = guard(async (e) => {
    e.preventDefault()
    const body = { ...form, price: Number(form.price), stock: Number(form.stock), category_id: form.category_id ? Number(form.category_id) : null }
    editing ? await api.updateProduct(editing, body) : await api.createProduct(body)
    setForm(empty)
    setEditing(null)
  })
  const edit = (p) => {
    setEditing(p.id)
    setForm({ ...p, category_id: p.category_id ?? '' })
    window.scrollTo(0, 0)
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  return (
    <>
      <h1>Quản trị</h1>
      <div className="tabs">
        <button className={tab === 'products' ? 'active' : ''} onClick={() => setTab('products')}>Sản phẩm</button>
        <button className={tab === 'orders' ? 'active' : ''} onClick={() => setTab('orders')}>Đơn hàng</button>
      </div>
      {error && <p className="error">{error}</p>}

      {tab === 'products' && (
        <>
          <form onSubmit={save} className="panel form inline">
            <input aria-label="Tên" placeholder="Tên" value={form.name} onChange={set('name')} required />
            <input aria-label="Giá (VND)" placeholder="Giá (VND)" type="number" step="1000" min="0" value={form.price} onChange={set('price')} required />
            <input aria-label="Tồn kho" placeholder="Tồn kho" type="number" value={form.stock} onChange={set('stock')} required />
            <select aria-label="Danh mục" value={form.category_id} onChange={set('category_id')}>
              <option value="">-- Danh mục --</option>
              {categories.map((c) => <option key={c.id} value={c.id}>{categoryName(c)}</option>)}
            </select>
            <input aria-label="URL ảnh" placeholder="URL ảnh" value={form.image_url} onChange={set('image_url')} />
            <input aria-label="Mô tả" placeholder="Mô tả" value={form.description} onChange={set('description')} />
            <button type="submit">{editing ? 'Cập nhật' : 'Thêm mới'}</button>
            {editing && <button type="button" className="btn-link" onClick={() => { setEditing(null); setForm(empty) }}>Hủy</button>}
          </form>
          <div className="table-wrap"><table>
            <thead><tr><th>ID</th><th>Tên</th><th>Danh mục</th><th>Giá</th><th>Tồn</th><th /></tr></thead>
            <tbody>
              {products.map((p) => (
                <tr key={p.id}>
                  <td>{p.id}</td><td>{p.name}</td><td>{categoryName(p.category)}</td><td>{money(p.price)}</td><td>{p.stock}</td>
                  <td>
                    <button className="btn-link" onClick={() => edit(p)}>Sửa</button>
                    <button className="btn-link danger" onClick={guard(() => confirm('Xóa sản phẩm?') && api.deleteProduct(p.id))}>Xóa</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table></div>
        </>
      )}

      {tab === 'orders' && (
        <div className="table-wrap"><table>
          <thead><tr><th>ID</th><th>Ngày</th><th>Địa chỉ</th><th>Tổng</th><th>Trạng thái</th></tr></thead>
          <tbody>
            {orders.map((o) => (
              <tr key={o.id}>
                <td>#{o.id}</td>
                <td>{new Date(o.created_at).toLocaleString('vi-VN')}</td>
                <td>{o.shipping_address}</td>
                <td>{money(o.total)}</td>
                <td>
                  <select aria-label={`Trạng thái đơn ${o.id}`} value={o.status} disabled={o.status === 'cancelled'} onChange={guard((e) => api.setOrderStatus(o.id, e.target.value))}>
                    {STATUSES.map((s) => <option key={s} value={s}>{STATUS_LABEL[s]}</option>)}
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table></div>
      )}
    </>
  )
}
