import { api } from './api'

/** Send the customer to the right place to pay an order. Returns a route to navigate to, or null. */
export async function startPayment(order) {
  if (order.payment_method === 'vnpay') {
    window.location.href = (await api.vnpay(order.id)).payment_url
    return null
  }
  if (order.payment_method === 'bank_transfer') return `/orders/${order.id}/pay`
  return '/orders'
}
