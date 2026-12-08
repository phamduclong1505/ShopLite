import { useEffect, useRef, useState } from 'react'
import { api } from '../api'

const SCRIPT_SRC = 'https://accounts.google.com/gsi/client'

function loadGoogleScript() {
  if (window.google?.accounts?.id) return Promise.resolve()
  return new Promise((resolve, reject) => {
    let s = document.querySelector(`script[src="${SCRIPT_SRC}"]`)
    if (!s) {
      s = document.createElement('script')
      s.src = SCRIPT_SRC
      s.async = true
      document.head.appendChild(s)
    }
    s.addEventListener('load', resolve)
    s.addEventListener('error', () => reject(new Error('Không tải được Google Sign-In')))
  })
}

/** Official "Sign in with Google" button. Renders nothing if the backend has no Google client id. */
export default function GoogleButton({ onCredential, onError }) {
  const ref = useRef(null)
  const [clientId, setClientId] = useState(null)

  useEffect(() => { api.authProviders().then((p) => setClientId(p.google_client_id)).catch(() => {}) }, [])

  useEffect(() => {
    if (!clientId) return
    let cancelled = false
    loadGoogleScript().then(() => {
      if (cancelled || !ref.current) return
      window.google.accounts.id.initialize({
        client_id: clientId,
        callback: (res) => onCredential(res.credential),
      })
      window.google.accounts.id.renderButton(ref.current, {
        theme: 'outline', size: 'large', text: 'signin_with', locale: 'vi', width: 320,
      })
    }).catch((e) => onError?.(e.message))
    return () => { cancelled = true }
  }, [clientId])

  if (!clientId) return null
  return (
    <>
      <div className="divider"><span>hoặc</span></div>
      <div ref={ref} className="google-btn" />
    </>
  )
}
