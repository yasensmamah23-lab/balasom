/* تطبيق بلسم: بيخزّن ملفات الواجهة الموجودة بهالقائمة لا غير.
   أي طلب ثاني (وأهمها script.google.com وبيانات المرضى) ما بنلمسه ولا بنخزّنه أبداً.
   إذا تغيّر ملف من القائمة (أيقونة، خط)، غيّر رقم النسخة. */
const CACHE = 'balsam-system-v1';
const PAGE = '/system/';
const FILES = [
  '/system/manifest.webmanifest',
  '/system/icons/icon-192.png',
  '/assets/favicon.png', '/assets/emblem-96.png', '/assets/logo-full.png',
  ...['arabic', 'latin'].flatMap(s => ['400', '500', '700'].map(w => `/assets/fonts/plex-${s}-${w}.woff2`))
];
const OFFLINE = `<!DOCTYPE html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>بلسم</title>
<body style="margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#FAF7EF;color:#0D3264;font:18px Tahoma,sans-serif;text-align:center"><div><p>ما في نت، جرّب بعد شوي</p>
<button onclick="location.reload()" style="border:0;border-radius:10px;padding:12px 22px;font:inherit;background:#0D3264;color:#fff">جرّب كمان مرة</button></div></body></html>`;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll([PAGE, ...FILES].map(u => new Request(u, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(ks => Promise.all(ks.filter(k => k.startsWith('balsam-system-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== self.location.origin) return;
  if (r.mode === 'navigate') {
    if (u.pathname === PAGE || u.pathname === PAGE + 'index.html') e.respondWith(page(r));
  } else if (FILES.includes(u.pathname)) {
    e.respondWith(caches.match(u.pathname, { cacheName: CACHE }).then(hit => hit || fetch(r)));
  }
});
/* الصفحة من النت أول، عشان أي تحديث يوصل فوراً. المخزّنة بس لما ما يكون في نت */
async function page(r) {
  try {
    const res = await fetch(PAGE, { cache: 'no-cache' });
    if (res.redirected) return fetch(r);
    if (res.ok) { const c = await caches.open(CACHE); await c.put(PAGE, res.clone()).catch(() => { }) }
    return res;
  } catch (err) {
    return (await caches.match(PAGE, { cacheName: CACHE })) || new Response(OFFLINE, { headers: { 'Content-Type': 'text/html; charset=utf-8' } });
  }
}
