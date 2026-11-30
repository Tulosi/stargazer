/* Stargazer service worker: lets the installed app open with no connection.
   It only ever touches the app's own files (the page, config.js, the manifest and icons).
   Everything else (Supabase sign-in and sync, Reddit, the archives, RedGifs, pictures and clips,
   the local relay, stargazer.zip) is left to the browser and never cached here.
   The page and config.js are network first, so a deploy or a new Supabase key shows up on the next load;
   the cached copy is only used when the network fails. */
const CACHE = 'stargazer-shell-v1';
const SHELL = ['./', 'index.html', 'config.js', 'manifest.webmanifest',
  'icons/icon-192.png', 'icons/icon-512.png', 'icons/maskable-512.png', 'icons/apple-touch-icon.png'];
const BASE = new URL('./', self.location).href;
const OWN = new Set(SHELL.map(p => new URL(p, BASE).href));

/* Everything that is not this site's own files skips the service worker entirely (Static Routing API, where the browser has it). Without this every
   picture, clip and Range request for a clip (each scrub asks for a new range) was first handed to this worker, which had to be woken up just to
   say "not mine", and that delay showed as slow clips and slow scrubbing. Browsers without it fall back to the fetch handler below. */
function bypass(e){
  try{
    if(!e.addRoutes || typeof URLPattern === 'undefined') return Promise.resolve();
    const own = new URLPattern({protocol: self.location.protocol.replace(':',''), hostname: self.location.hostname, port: self.location.port});
    const rules = [{not: {urlPattern: own}}, {requestDestination: 'video'}, {requestDestination: 'audio'}];
    // one call per rule: a browser that does not know one kind of condition refuses only that rule
    return Promise.all(rules.map(c => { try{ return Promise.resolve(e.addRoutes({condition: c, source: 'network'})).catch(() => {}); }catch(err){ return null; } }));
  }catch(err){ return Promise.resolve(); }
}
self.addEventListener('install', e => {
  e.waitUntil(bypass(e));
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL.map(p => new Request(p, {cache: 'reload'})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('stargazer-shell-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if(r.method !== 'GET' || r.headers.has('range')) return;   // media Range requests always go straight to the network
  const u = new URL(r.url); u.search = ''; u.hash = '';
  const nav = r.mode === 'navigate' && u.href.startsWith(BASE) && (u.href === BASE || u.href === BASE + 'index.html');
  if(!nav && !OWN.has(u.href)) return;          // not ours: the browser handles it as if there were no service worker
  const key = nav ? BASE + 'index.html' : u.href;
  const icon = /\/icons\/|manifest\.webmanifest$/.test(key);
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    if(icon){ const hit = await c.match(key); if(hit) return hit; }
    try{
      const res = await fetch(r);
      if(res.ok && res.type === 'basic') c.put(key, res.clone());
      return res;
    }catch(err){
      const hit = await c.match(key);
      if(hit) return hit;
      throw err;
    }
  })());
});
