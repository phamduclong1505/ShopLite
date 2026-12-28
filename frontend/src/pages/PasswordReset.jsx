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
    <form onSubmit={submit} className="panel form auth">
      <h1>Quên mật khẩu</h1>
      {done
        ? <p className="success">Nếu email tồn tại, link đặt lại mật khẩu đã được gửi. Hãy kiểm tra hộp thư.</p>
        : <>
            <label>Email<input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required /></label>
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
    <form onSubmit={submit} className="panel form auth">
      <h1>Đặt lại mật khẩu</h1>
      <label>Mật khẩu mới<input type="password" value={pw.a} onChange={(e) => setPw({ ...pw, a: e.target.value })} required minLength={6} /></label>
      <label>Nhập lại mật khẩu mới<input type="password" value={pw.b} onChange={(e) => setPw({ ...pw, b: e.target.value })} required minLength={6} /></label>
      {error && <p className="error">{error}</p>}
      <button type="submit">Đặt lại mật khẩu</button>
    </form>
  )
}
