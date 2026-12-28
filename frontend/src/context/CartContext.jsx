import { createContext, useContext, useEffect, useState } from 'react'

const CartContext = createContext(null)

export function CartProvider({ children }) {
  const [items, setItems] = useState(() => JSON.parse(localStorage.getItem('cart') || '[]'))
  useEffect(() => localStorage.setItem('cart', JSON.stringify(items)), [items])

  const [notice, setNotice] = useState(null) // last added product, shown by <Toast>

  const add = (product, qty = 1, { silent = false } = {}) => {
    if (!silent) setNotice({ key: Date.now(), name: product.name })
    setItems((prev) => {
      const found = prev.find((i) => i.product.id === product.id)
      if (found) return prev.map((i) => (i.product.id === product.id ? { ...i, qty: Math.min(i.qty + qty, product.stock) } : i))
      return [...prev, { product, qty }]
    })
  }
  const setQty = (id, qty) => setItems((prev) => prev.map((i) => (i.product.id === id ? { ...i, qty } : i)).filter((i) => i.qty > 0))
  const remove = (id) => setItems((prev) => prev.filter((i) => i.product.id !== id))
  const clear = () => setItems([])
  const total = items.reduce((s, i) => s + i.product.price * i.qty, 0)
  const count = items.reduce((s, i) => s + i.qty, 0)

  return <CartContext.Provider value={{ items, add, setQty, remove, clear, total, count, notice, setNotice }}>{children}</CartContext.Provider>
}

export const useCart = () => useContext(CartContext)
