export const money = (v) => Number(v).toLocaleString('vi-VN', { style: 'currency', currency: 'VND' })

export const PAYMENT_LABEL = {
  bank_transfer: 'Chuyển khoản ngân hàng (VietQR)',
}

export const STATUS_LABEL = {
  pending: 'Chờ xử lý', paid: 'Đã thanh toán', shipped: 'Đã giao', cancelled: 'Đã hủy',
}
