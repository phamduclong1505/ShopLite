import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'
import GoogleButton from '../components/GoogleButton'

export default function Login({ mode = 'login' }) {
  const isRegister = mode === 'register'
  const [form, setForm] = useState({ email: '', password: '', full_name: '' })
  const [error, setError] = useState('')
  const { login, loginWithGoogle } = useAuth()
  const navigate = useNavigate()
  const from = useLocation().state?.from?.pathname || '/'

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (isRegister) await api.register(form)
      await login(form.email, form.password)
      navigate(from, { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }
  const google = async (credential) => {
    setError('')
    try {
      await loginWithGoogle(credential)
      navigate(from, { replace: true })
    } catch (err) {
      setError(err.message)
    }
  }
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  return (
    <form onSubmit={submit} className="form auth">
      <h2>{isRegister ? 'Đăng ký' : 'Đăng nhập'}</h2>
      {isRegister && <input placeholder="Họ tên" value={form.full_name} onChange={set('full_name')} required />}
      <input type="email" placeholder="Email" value={form.email} onChange={set('email')} required />
      <input type="password" placeholder="Mật khẩu" value={form.password} onChange={set('password')} required minLength={6} />
      {error && <p className="error">{error}</p>}
      <button type="submit">{isRegister ? 'Tạo tài khoản' : 'Đăng nhập'}</button>
      <GoogleButton onCredential={google} onError={setError} />
      {isRegister
        ? <p>Đã có tài khoản? <Link to="/login">Đăng nhập</Link></p>
        : <>
            <p>Chưa có tài khoản? <Link to="/register">Đăng ký</Link></p>
            <p><Link to="/forgot-password">Quên mật khẩu?</Link></p>
          </>}
    </form>
  )
}
