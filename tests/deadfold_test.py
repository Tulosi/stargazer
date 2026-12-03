"""Audit 3, phase 3 (dead content): a post known dead is hidden in the first render even before its preview data is read; a post found dead while the
feed is on screen leaves on its own (its card fades away while the others glide into place) instead of the whole feed being rebuilt.
Run: python tests/deadfold_test.py"""
import os
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
H = 'id,permalink,starred,updated,deleted\r\n'
ROWS = ''.join('d%05d,https://www.reddit.com/r/pics/comments/d%05d/t/,0,%d,0\r\n' % (i, i, 100000 - i) for i in range(60))
GIF = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
SEED = """async([t,g])=>{ await persistRec({id:'x',name:'x.csv',text:t,handle:null,updated:Date.now()}); await activate(await idbReq('csv','readonly',s=>s.get('x'))); for(const k in META) delete META[k]; startCsvMode();
  state.sort = 'saved'; POSTS.forEach((p,i)=>{ META[p.id]={t:'Pic '+i,o:0,th:g+'#'+i,m:'image',u:'',n:0,s:0,a:'',c:1700000000+i,w:400,h:300+(i%5)*40}; });
  state.hideBroken = true; onMeta(POSTS); refresh(); }"""
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    pg = b.new_page(viewport={'width': 1200, 'height': 900}); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:')) else r.abort())
    pg.goto(PAGE); pg.wait_for_timeout(600); ev = pg.evaluate
    ev(SEED, [H + ROWS, GIF]); pg.wait_for_timeout(1200)
    # item 14: known dead before the preview data is read
    r = ev("""()=>{ const a = POSTS[3], c = POSTS[4]; const ma = META[a.id], mc = META[c.id]; delete META[a.id]; delete META[c.id];
      IMGFAIL[a.id] = Date.now(); HEALTH[c.id] = {k:'dead', i:0, g:'x', t:Date.now()}; const was = metaOK; metaOK = false;
      const out = {imgfail: isUnavailable(a), health: isUnavailable(c), other: isUnavailable(POSTS[5]) };
      metaOK = was; META[a.id] = ma; META[c.id] = mc; delete IMGFAIL[a.id]; delete HEALTH[c.id]; return out; }""")
    check('a post whose pictures all failed last visit is hidden before its preview data is read', r['imgfail'])
    check('so is a post the link check found dead', r['health'])
    check('an unknown post is not', not r['other'])
    # item 15: a visible post found dead leaves on its own
    before = ev("""()=>{ window._cards = [...document.getElementById('grid').children]; window._sy = scrollY; return _cards.length; }""")
    ev("""()=>{ anyImgOK = true; window._gone = POSTS[2]; window._goneEl = cardEls.get(_gone.id); IMGFAIL[_gone.id] = Date.now(); refresh(); }""")
    r = ev("""()=>{ const kids = [...document.getElementById('grid').children]; return {
        gone: !kids.includes(_goneEl), kept: _cards.filter(c=>c!==_goneEl).every(c=>kids.includes(c)), ghost: document.querySelectorAll('.fold-ghost').length,
        order: kids.slice(0, 5).map(c=>c._p.id).join(',') === list.slice(0, 5).map(q=>q.id).join(','), first: kids[0]._p === list[0] }; }""")
    check('the dead card leaves the feed', r['gone'])
    check('every other card stays the same element (no rebuild)', r['kept'])
    check('the cards on the page still follow the list', r['order'] and r['first'])
    check('a fading copy is shown where it stood', r['ghost'] == 1)
    pg.wait_for_timeout(600)
    check('and is gone after the fade', ev("document.querySelectorAll('.fold-ghost').length") == 0)
    # a change that is not just removals still rebuilds as before
    ev("state.sort = 'new'; refresh()"); pg.wait_for_timeout(100)
    check('a sort change still builds the feed in the new order', ev("[...document.getElementById('grid').children].slice(0,3).map(c=>c._p.id).join(',') === list.slice(0,3).map(q=>q.id).join(',')"))
    check('no page errors', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
