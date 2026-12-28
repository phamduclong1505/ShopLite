import { useEffect, useState } from 'react'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'

const Stars = ({ n }) => <span className="stars">{'★'.repeat(n)}{'☆'.repeat(5 - n)}</span>

export default function Reviews({ productId }) {
  const { user } = useAuth()
  const [data, setData] = useState({ average: null, count: 0, items: [] })
  const [form, setForm] = useState({ rating: 5, comment: '' })
  const [error, setError] = useState('')
  const load = () => api.reviews(productId).then(setData).catch((e) => setError(e.message))
  useEffect(() => { load() }, [productId])

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.addReview(productId, form)
      setForm({ rating: 5, comment: '' })
      load()
    } catch (err) {
      setError(err.message)
    }
  }
  const reviewed = user && data.items.some((r) => r.user.id === user.id)

  return (
    <section className="panel reviews">
      <h2>Đánh giá {data.count > 0 && <>— <Stars n={Math.round(data.average)} /> {data.average}/5 ({data.count})</>}</h2>
      {user && !reviewed && (
        <form onSubmit={submit} className="form">
          <select aria-label="Số sao" value={form.rating} onChange={(e) => setForm({ ...form, rating: Number(e.target.value) })}>
            {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n} sao</option>)}
          </select>
          <textarea aria-label="Nhận xét" placeholder="Nhận xét của bạn (chỉ người đã mua mới đánh giá được)" value={form.comment}
            onChange={(e) => setForm({ ...form, comment: e.target.value })} maxLength={2000} />
          {error && <p className="error">{error}</p>}
          <button type="submit">Gửi đánh giá</button>
        </form>
      )}
      {!data.items.length && <p className="muted">Chưa có đánh giá.</p>}
      {data.items.map((r) => (
        <div key={r.id} className="review">
          <Stars n={r.rating} /> <strong>{r.user.full_name}</strong>{' '}
          <span className="muted">{new Date(r.created_at).toLocaleDateString('vi-VN')}</span>
          {r.comment && <p>{r.comment}</p>}
        </div>
      ))}
    </section>
  )
}
