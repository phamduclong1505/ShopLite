import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { api } from '../api'

export function ForgotPassword() {
  const [email, setEmail] = useState('')
  const [done, setDone] = useState(false)
  const [error, setError] = useState('')
  const submit = async (e) => {
    e.preventDefault()
    try { await api.forgotPassword(email); setDone(true) } catch (err) { setError(err.message) }
  }
  return (
    <form onSubmit={submit} className="form auth">
      <h2>Quên mật khẩu</h2>
      {done
        ? <p className="success">Nếu email tồn tại, link đặt lại mật khẩu đã được gửi. Hãy kiểm tra hộp thư.</p>
        : <>
            <input type="email" placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} required />
            {error && <p className="error">{error}</p>}
            <button type="submit">Gửi link đặt lại</button>
          </>}
      <p><Link to="/login">Quay lại đăng nhập</Link></p>
    </form>
  )
}

export function ResetPassword() {
  const [params] = useSearchParams()
  const [pw, setPw] = useState({ a: '', b: '' })
  const [error, setError] = useState('')
  const navigate = useNavigate()
  const submit = async (e) => {
    e.preventDefault()
    if (pw.a !== pw.b) return setError('Mật khẩu xác nhận không khớp')
    try {
      await api.resetPassword(params.get('token') || '', pw.a)
      navigate('/login', { replace: true })
    } catch (err) { setError(err.message) }
  }
  return (
    <form onSubmit={submit} className="form auth">
      <h2>Đặt lại mật khẩu</h2>
      <input type="password" placeholder="Mật khẩu mới" value={pw.a} onChange={(e) => setPw({ ...pw, a: e.target.value })} required minLength={6} />
      <input type="password" placeholder="Nhập lại mật khẩu mới" value={pw.b} onChange={(e) => setPw({ ...pw, b: e.target.value })} required minLength={6} />
      {error && <p className="error">{error}</p>}
      <button type="submit">Đặt lại mật khẩu</button>
    </form>
  )
}
