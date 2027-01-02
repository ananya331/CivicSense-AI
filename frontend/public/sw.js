// A network-only application with a fixed, public offline help page.
const prefix = 'civic-public-'
const version = prefix + '1'
const help = '/offline.html'
self.addEventListener('install', (event) => {
  event.waitUntil(
    caches
      .open(version)
      .then((cache) =>
        cache.add(new Request(help, { credentials: 'omit', cache: 'reload' })),
      ),
  )
})
self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) =>
        Promise.all(
          keys
            .filter((k) => k.startsWith(prefix) && k !== version)
            .map((k) => caches.delete(k)),
        ),
      )
      .then(() => self.clients.claim()),
  )
})
self.addEventListener('fetch', (event) => {
  const { request } = event
  const url = new URL(request.url)
  if (
    request.method !== 'GET' ||
    request.mode !== 'navigate' ||
    url.origin !== location.origin ||
    url.pathname.startsWith('/api/')
  )
    return
  event.respondWith(
    fetch(request).catch(async () => (await caches.open(version)).match(help)),
  )
})
