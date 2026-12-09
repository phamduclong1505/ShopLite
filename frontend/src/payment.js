/** Send the customer to the right place to pay an order. Returns a route to navigate to, or null. */
export function startPayment(order) {
  if (order.payment_method === 'bank_transfer') return `/orders/${order.id}/pay`
  return '/orders'
}
