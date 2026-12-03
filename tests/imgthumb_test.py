"""A tile asks imgur for its 640px still thumbnail (ID + 'l'.jpg) before any full-size imgur file, also on GIF / video posts, where it is not
frozen as a moving file; album links get none. Run: python tests/imgthumb_test.py"""
import os
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    pg = b.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:')) else r.abort())
    pg.goto(PAGE); pg.wait_for_timeout(500); ev = pg.evaluate
    c = ev("""(()=>{ const p = {id:'t1', sub:'pics', link:'https://www.reddit.com/r/pics/comments/t1/x/'};
      META.t1 = {t:'x', m:'image', u:'https://i.imgur.com/AbCdEfG.jpg', th:'', n:0, s:0, a:'', c:0}; const a = imgCandidates(p);
      META.t1 = {t:'x', m:'gif', u:'https://imgur.com/AbCdE', th:'https://external-preview.redd.it/z.gif?format=png8&s=1', n:0, s:0, a:'', c:0}; const g = imgCandidates(p);
      META.t1 = {t:'x', m:'image', u:'https://imgur.com/a/AbCdEfG', th:'', n:0, s:0, a:'', c:0}; const al = imgCandidates(p);
      return {a, g, al, mv: mayMove('https://i.imgur.com/AbCdEl.jpg', p), real: (META.t1.m='gif', mayMove('https://i.imgur.com/AbCdEfG.jpg', p)), still: mayMove('https://i.imgur.com/AbCdEl.jpg', p)}; })()""")
    check('a direct imgur picture: the 640px still comes before the full file (%s)' % c['a'][:2], c['a'][0] == 'https://i.imgur.com/AbCdEfGl.jpg' and c['a'][1] == 'https://i.imgur.com/AbCdEfG.jpg')
    check("a GIF post: Reddit's preview first, then imgur's still, the moving file last (%s)" % c['g'], c['g'][1] == 'https://i.imgur.com/AbCdEl.jpg' and c['g'].index('https://i.imgur.com/AbCdE.jpg') > 1)
    check('an album link gets no imgur address', not any('imgur' in u for u in c['al']))
    check('the thumbnail is never treated as a moving file; the full file on a GIF post is', not c['still'] and c['real'])
    check('no page errors', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
