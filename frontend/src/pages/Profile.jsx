import { useState } from 'react'
import { api } from '../api'
import { useAuth } from '../context/AuthContext'

export default function Profile() {
  const { user, setUser } = useAuth()
  const [name, setName] = useState(user.full_name)
  const [pw, setPw] = useState({ current_password: '', new_password: '', confirm: '' })
  const [msg, setMsg] = useState({ profile: '', password: '', error: '' })

  const saveName = async (e) => {
    e.preventDefault()
    try {
      setUser(await api.updateProfile({ full_name: name }))
      setMsg({ profile: 'Đã lưu họ tên.', password: '', error: '' })
    } catch (err) { setMsg({ profile: '', password: '', error: err.message }) }
  }
  const savePassword = async (e) => {
    e.preventDefault()
    if (pw.new_password !== pw.confirm) return setMsg({ profile: '', password: '', error: 'Mật khẩu xác nhận không khớp' })
    try {
      await api.changePassword({ current_password: pw.current_password, new_password: pw.new_password })
      setPw({ current_password: '', new_password: '', confirm: '' })
      if (!user.has_password) setUser({ ...user, has_password: true })
      setMsg({ profile: '', password: 'Đã đổi mật khẩu.', error: '' })
    } catch (err) { setMsg({ profile: '', password: '', error: err.message }) }
  }
  const set = (k) => (e) => setPw({ ...pw, [k]: e.target.value })

  return (
    <div className="profile">
      <h1>Tài khoản</h1>
      <p className="muted">{user.email}{user.role === 'admin' && ' · Quản trị viên'}</p>
      {msg.error && <p className="error">{msg.error}</p>}
      <div className="two-col">
      <form onSubmit={saveName} className="panel form">
        <h2>Thông tin</h2>
        <label>Họ tên<input autoComplete="name" value={name} onChange={(e) => setName(e.target.value)} required maxLength={100} /></label>
        {msg.profile && <p className="success">{msg.profile}</p>}
        <button type="submit">Lưu</button>
      </form>
      <form onSubmit={savePassword} className="panel form">
        <h2>{user.has_password ? 'Đổi mật khẩu' : 'Tạo mật khẩu'}</h2>
        {!user.has_password && <p className="muted">Bạn đang đăng nhập bằng Google. Tạo mật khẩu để có thể đăng nhập bằng email.</p>}
        {user.has_password && <label>Mật khẩu hiện tại<input type="password" value={pw.current_password} onChange={set('current_password')} required /></label>}
        <label>Mật khẩu mới<input type="password" value={pw.new_password} onChange={set('new_password')} required minLength={6} /></label>
        <label>Nhập lại mật khẩu mới<input type="password" value={pw.confirm} onChange={set('confirm')} required minLength={6} /></label>
        {msg.password && <p className="success">{msg.password}</p>}
        <button type="submit">{user.has_password ? 'Đổi mật khẩu' : 'Tạo mật khẩu'}</button>
      </form>
      </div>
    </div>
  )
}
