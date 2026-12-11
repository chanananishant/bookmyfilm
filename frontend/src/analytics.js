const CONSENT_KEY = 'cookie-consent'

export function getConsent() {
  try {
    return localStorage.getItem(CONSENT_KEY)
  } catch {
    return null
  }
}

export function setConsent(value) {
  try {
    localStorage.setItem(CONSENT_KEY, value)
  } catch {
    // Storage unavailable: the choice only applies to this visit.
  }
  if (value === 'accepted') window.loadGoogleTag?.()
}

export function track(event, params = {}) {
  if (getConsent() !== 'accepted') return
  window.dataLayer = window.dataLayer || []
  window.dataLayer.push({ event, ...params })
}
