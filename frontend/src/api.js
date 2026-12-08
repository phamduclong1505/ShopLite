const getToken = () => localStorage.getItem('token')

async function request(path, { method = 'GET', body, form } = {}) {
  const headers = {}
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`
  let payload
  if (form) {
    payload = new URLSearchParams(form)
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json'
    payload = JSON.stringify(body)
  }
  const res = await fetch(`/api${path}`, { method, headers, body: payload })
  if (res.status === 204) return null
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const detail = Array.isArray(data.detail) ? data.detail.map((d) => d.msg).join(', ') : data.detail
    throw new Error(detail || `Request failed (${res.status})`)
  }
  return data
}

export const api = {
  login: (email, password) => request('/auth/login', { method: 'POST', form: { username: email, password } }),
  register: (body) => request('/auth/register', { method: 'POST', body }),
  me: () => request('/auth/me'),
  authProviders: () => request('/auth/providers'),
  googleLogin: (credential) => request('/auth/google', { method: 'POST', body: { credential } }),
  updateProfile: (body) => request('/auth/me', { method: 'PATCH', body }),
  changePassword: (body) => request('/auth/change-password', { method: 'POST', body }),
  forgotPassword: (email) => request('/auth/forgot-password', { method: 'POST', body: { email } }),
  resetPassword: (token, new_password) => request('/auth/reset-password', { method: 'POST', body: { token, new_password } }),
  reviews: (productId) => request(`/products/${productId}/reviews`),
  addReview: (productId, body) => request(`/products/${productId}/reviews`, { method: 'POST', body }),
  order: (id) => request(`/orders/${id}`),
  vnpay: (orderId) => request(`/orders/${orderId}/vnpay`, { method: 'POST' }),
  bankTransfer: (orderId) => request(`/orders/${orderId}/bank-transfer`),
  categories: () => request('/categories'),
  products: (params) => request(`/products?${new URLSearchParams(params)}`),
  product: (id) => request(`/products/${id}`),
  createProduct: (body) => request('/products', { method: 'POST', body }),
  updateProduct: (id, body) => request(`/products/${id}`, { method: 'PATCH', body }),
  deleteProduct: (id) => request(`/products/${id}`, { method: 'DELETE' }),
  createOrder: (body) => request('/orders', { method: 'POST', body }),
  myOrders: () => request('/orders/me'),
  cancelOrder: (id) => request(`/orders/${id}/cancel`, { method: 'POST' }),
  allOrders: () => request('/orders'),
  setOrderStatus: (id, status) => request(`/orders/${id}/status`, { method: 'PATCH', body: { status } }),
}
