export const money = (v) => Number(v).toLocaleString('vi-VN', { style: 'currency', currency: 'VND' })

export const PAYMENT_LABEL = {
  cod: 'Thanh toán khi nhận hàng (COD)',
  bank_transfer: 'Chuyển khoản ngân hàng (VietQR)',
  vnpay: 'VNPay (ATM / Visa / QR)',
}

export const STATUS_LABEL = {
  pending: 'Chờ xử lý', paid: 'Đã thanh toán', shipped: 'Đã giao', cancelled: 'Đã hủy',
}
