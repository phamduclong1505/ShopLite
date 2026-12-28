import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { money } from '../format'

/** Shows the VietQR code and polls the order until SePay confirms the transfer. */
export default function BankTransfer() {
  const { id } = useParams()
  const [info, setInfo] = useState(null)
  const [status, setStatus] = useState('pending')
  const [error, setError] = useState('')

  useEffect(() => { api.bankTransfer(id).then(setInfo).catch((e) => setError(e.message)) }, [id])
  useEffect(() => {
    if (status !== 'pending') return
    const t = setInterval(() => api.order(id).then((o) => setStatus(o.status)).catch(() => {}), 5000)
    return () => clearInterval(t)
  }, [id, status])

  const copy = (text) => navigator.clipboard?.writeText(String(text))

  if (status === 'paid') return (
    <div className="panel pay-box">
      <h1 className="success">Đã nhận thanh toán đơn #{id}</h1>
      <p>Cảm ơn bạn! Đơn hàng đang được chuẩn bị.</p>
      <Link to="/orders">Xem đơn hàng</Link>
    </div>
  )
  if (error) return <p className="error">{error} — <Link to="/orders">Quay lại đơn hàng</Link></p>
  if (!info) return <p>Đang tải...</p>

  return (
    <div className="panel pay-box">
      <h1>Chuyển khoản cho đơn #{id}</h1>
      <p>Mở app ngân hàng, quét mã QR bên dưới. Số tiền và nội dung đã được điền sẵn.</p>
      <img src={info.qr_url} alt="Mã VietQR" className="qr" />
      <table>
        <tbody>
          <tr><td>Ngân hàng</td><td>{info.bank_id}</td><td /></tr>
          <tr><td>Số tài khoản</td><td><strong>{info.account_no}</strong></td><td><button className="btn-link" onClick={() => copy(info.account_no)}>Sao chép</button></td></tr>
          <tr><td>Chủ tài khoản</td><td>{info.account_name}</td><td /></tr>
          <tr><td>Số tiền</td><td><strong>{money(info.amount)}</strong></td><td><button className="btn-link" onClick={() => copy(info.amount)}>Sao chép</button></td></tr>
          <tr><td>Nội dung</td><td><strong>{info.content}</strong></td><td><button className="btn-link" onClick={() => copy(info.content)}>Sao chép</button></td></tr>
        </tbody>
      </table>
      <p className="muted">Giữ nguyên nội dung <strong>{info.content}</strong> để hệ thống tự xác nhận. Trang sẽ tự cập nhật khi nhận được tiền (thường dưới 1 phút).</p>
      <Link to="/orders">Thanh toán sau</Link>
    </div>
  )
}
