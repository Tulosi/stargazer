"""Installable app: manifest, icons, iOS tags and the offline service worker; the file:// page skips them. Run: python tests/pwa_test.py"""
import os, json, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=SITE)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = 'http://127.0.0.1:%d/' % port
man = json.load(open(os.path.join(SITE, 'manifest.webmanifest')))
check('manifest names the app and opens standalone', man['name'] == 'Stargazer' and man['display'] == 'standalone' and man['start_url'] == './')
sizes = {(i['sizes'], i.get('purpose', 'any')) for i in man['icons']}
check('manifest has 192 / 512 icons and a maskable one', {('192x192', 'any'), ('512x512', 'any'), ('512x512', 'maskable')} <= sizes)
for i in man['icons'] + [{'src': 'icons/apple-touch-icon.png'}]:
    check('icon file exists: ' + i['src'], os.path.isfile(os.path.join(SITE, i['src'])))
with sync_playwright() as p:
    b = p.chromium.launch()
    # file:// (the standalone download): no manifest link, no service worker, the embedded touch icon stays
    pg = b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith('file:') else r.abort())
    pg.goto('file://' + os.path.join(SITE, 'index.html')); pg.wait_for_timeout(500)
    check('file:// has no manifest link', pg.evaluate("!document.querySelector('link[rel=manifest]')"))
    check('file:// keeps the embedded touch icon', pg.evaluate("document.getElementById('touchicon').getAttribute('href').startsWith('data:')"))
    check('file:// no page errors', not errs); pg.close()
    # served over http: installable and works offline
    ctx = b.new_context(); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    outside = []
    ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(URL) else (outside.append(r.request.url), r.abort()))
    pg.goto(URL); pg.wait_for_timeout(300)
    check('manifest link added', pg.evaluate("document.querySelector('link[rel=manifest]').getAttribute('href')") == 'manifest.webmanifest')
    check('iOS tags present', pg.evaluate("['apple-mobile-web-app-capable','apple-mobile-web-app-title','apple-mobile-web-app-status-bar-style'].every(n=>document.querySelector('meta[name='+n+']'))"))
    check('touch icon is the file', pg.evaluate("document.getElementById('touchicon').getAttribute('href')") == 'icons/apple-touch-icon.png')
    pg.evaluate("navigator.serviceWorker.ready.then(()=>1)")
    pg.reload(); pg.wait_for_timeout(300)
    check('service worker controls the page', pg.evaluate("!!navigator.serviceWorker.controller"))
    cached = pg.evaluate("caches.open('stargazer-shell-v1').then(c=>c.keys()).then(k=>k.map(r=>new URL(r.url).pathname))")
    check('app shell cached (page, config.js, icons)', all(x in cached for x in ['/index.html', '/config.js', '/icons/icon-192.png']))
    check('nothing outside the app shell cached', all(x in ['/', '/index.html', '/config.js', '/manifest.webmanifest'] or x.startswith('/icons/') for x in cached))
    # a request the page makes to another path on this host (the relay) is not answered from the cache
    st = pg.evaluate("fetch('relay/hot/pics').then(r=>r.status).catch(()=>-1)")
    check('relay path goes to the network (404 here)', st == 404)
    ctx.set_offline(True)
    pg.reload(); pg.wait_for_timeout(600)
    check('opens offline', pg.evaluate("!!document.querySelector('#navbtns') && document.title.length>0"))
    check('offline: Open CSV still there', pg.evaluate("!!document.querySelector('#csvOpen')"))
    check('no page errors over http', not errs)
    ctx.close(); b.close()
srv.shutdown()
print('ALL PASS' if not bad else 'FAILED: ' + ', '.join(bad))
