// Sets the page title and the meta tags that search engines and
// link previews read. index.html holds the same defaults for the home page.

export const SITE_URL = 'https://bookmyfilm.de'
export const DEFAULT_TITLE = 'Kinoprogramm München – Alle Kinos auf einen Blick | bookmyfilm'
export const DEFAULT_DESCRIPTION =
  'Aktuelles Kinoprogramm für München: alle Filme, Spielzeiten und Kinos auf einen Blick. Schnell den passenden Film finden – kostenlos und ohne Anmeldung.'
export const DEFAULT_IMAGE = `${SITE_URL}/og-image-de-1200x630.png`

function setMeta(attr, key, content) {
  let el = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!el) {
    el = document.createElement('meta')
    el.setAttribute(attr, key)
    document.head.appendChild(el)
  }
  el.setAttribute('content', content)
}

function setCanonical(href) {
  let el = document.head.querySelector('link[rel="canonical"]')
  if (!el) {
    el = document.createElement('link')
    el.setAttribute('rel', 'canonical')
    document.head.appendChild(el)
  }
  el.setAttribute('href', href)
}

// Shortens text to a search-snippet length without cutting a word in half.
export function shorten(text, max = 155) {
  const clean = String(text ?? '').replace(/\s+/g, ' ').trim()
  if (clean.length <= max) return clean
  const cut = clean.slice(0, max - 1)
  return cut.slice(0, cut.lastIndexOf(' ')) + '…'
}

export function setPageMeta({
  title = DEFAULT_TITLE,
  description = DEFAULT_DESCRIPTION,
  path = '/',
  image = DEFAULT_IMAGE,
} = {}) {
  const url = SITE_URL + path
  document.title = title
  setMeta('name', 'description', description)
  setMeta('property', 'og:title', title)
  setMeta('property', 'og:description', description)
  setMeta('property', 'og:url', url)
  setMeta('property', 'og:image', image)
  setMeta('name', 'twitter:title', title)
  setMeta('name', 'twitter:description', description)
  setMeta('name', 'twitter:image', image)
  setCanonical(url)
}
