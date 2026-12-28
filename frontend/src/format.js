export const money = (v) => Number(v).toLocaleString('vi-VN', { style: 'currency', currency: 'VND' })

export const PAYMENT_LABEL = {
  bank_transfer: 'Chuyển khoản ngân hàng (VietQR)',
}

export const STATUS_LABEL = {
  pending: 'Chờ xử lý', paid: 'Đã thanh toán', shipped: 'Đã giao', cancelled: 'Đã hủy',
}

// Categories are stored in English; unknown names are shown as they are.
const CATEGORY_LABEL = {
  Accessory: 'Phụ kiện', Audio: 'Âm thanh', Laptop: 'Laptop', Monitor: 'Màn hình',
  Phone: 'Điện thoại', Smartwatch: 'Đồng hồ', Tablet: 'Máy tính bảng',
}
export const categoryName = (c) => (c ? CATEGORY_LABEL[c.name] || c.name : '')
