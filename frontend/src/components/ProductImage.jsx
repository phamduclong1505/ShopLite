import { useState } from 'react'
import ProductArt from './ProductArt'

// Old seed data pointed at picsum.photos, which serves random landscapes: treat those as "no photo".
const isPlaceholder = (url) => url.startsWith('https://picsum.photos/')

/** Product photo; falls back to a drawing when the URL is empty, a placeholder or broken. */
export default function ProductImage({ product }) {
  const [failedUrl, setFailedUrl] = useState(null)
  const url = product.image_url
  if (!url || isPlaceholder(url) || failedUrl === url) return <ProductArt product={product} />
  return <img className="photo" src={url} alt={product.name} loading="lazy" onError={() => setFailedUrl(url)} />
}
