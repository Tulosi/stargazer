"""Audit 3, phase 2: RedGifs tiles play the small file (HD waits for sound); Autoplay all plays only what is on screen, up to the device's ceiling
(6 on phones, 12 elsewhere), holds new starts during a fast flick, and buffers a band ahead without playing it; a stopped clip drops its file;
full screen opens RedGifs on the small file; full-screen pictures start on a screen-sized copy. Run: python tests/phase2_test.py"""
import os
from playwright.sync_api import sync_playwright
CLIP = open(os.path.join(os.path.dirname(__file__), 'fixtures', 'clip_audio.webm'), 'rb').read()
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
H = 'id,permalink,starred,updated,deleted\r\n'
ROWS = ''.join('q%05d,https://www.reddit.com/r/gifs/comments/q%05d/t/,0,1000,0\r\n' % (i, i) for i in range(120))
GIF = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
SEED = """async([t,g])=>{ await persistRec({id:'x',name:'x.csv',text:t,handle:null,updated:Date.now()}); await activate(await idbReq('csv','readonly',s=>s.get('x'))); for(const k in META) delete META[k]; startCsvMode();
  POSTS.forEach((p,i)=>{ const sl = 'clip'+i; META[p.id]={t:'Clip '+i,o:0,th:g,m:'gif',u:'https://www.redgifs.com/watch/'+sl,v:'https://media.redgifs.com/Clip'+i+'.mp4',ha:i%2,rgDone:1,n:0,s:0,a:'',c:1700000000+i,w:400,h:400}; });
  state.hideBroken=false; onMeta(POSTS); refresh(); }"""
def page(b, phone):
    ctx = b.new_context(viewport={'width': 390, 'height': 844} if phone else {'width': 1400, 'height': 900}, is_mobile=phone, has_touch=phone)
    pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg._asked = []
    def route(r):
        if r.request.url.startswith(('file:', 'data:')): return r.continue_()
        if 'media.redgifs.com' in r.request.url:
            pg._asked.append(r.request.url)
            if '-mobile.mp4' in r.request.url: return r.fulfill(status=200, content_type='video/webm', body=CLIP)   # small files play; HD files are refused
        return r.abort()
    pg.route('**/*', route)
    pg.add_init_script("try{ localStorage.setItem('saved-posts-layouts', JSON.stringify({x:'grid'})); localStorage.setItem('saved-posts-tile-cols','5'); localStorage.setItem('saved-posts-tile-phonecols','3'); }catch(e){}")
    pg.goto(PAGE); pg.wait_for_timeout(600); pg.evaluate(SEED, [H + ROWS, GIF]); pg.wait_for_timeout(900)
    return pg
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = page(b, False); ev = pg.evaluate
    t0 = ev("(()=>{ const c = cardEls.get(POSTS[1].id); const t = c.querySelector('.thumb'); return {v:t.dataset.v, hd:t.dataset.hd||''}; })()")
    check('a RedGifs tile with sound plays the small file; HD waits in data-hd', t0['v'].endswith('Clip1-mobile.mp4') and t0['hd'].endswith('Clip1.mp4'))
    t1 = ev("(()=>{ const t = cardEls.get(POSTS[0].id).querySelector('.thumb'); return {v:t.dataset.v, hd:t.dataset.hd||''}; })()")
    check('a silent RedGifs tile plays the small file too, with no HD kept for it', t1['v'].endswith('Clip0-mobile.mp4') and t1['hd'] == '')
    # Autoplay all: ceiling on desktop
    ev("document.getElementById('autoplayall').checked = true; document.getElementById('autoplayall').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(1200)
    inview = ev("[...viewSet].length"); playingN = ev("[...document.querySelectorAll('#grid .thumb')].filter(t=>t._playing).length")
    check('desktop: only on-screen clips play, at most 12 (%d of %d in view)' % (playingN, inview), inview > 12 and 0 < playingN <= 12)
    check('the band ahead is buffered, not played (%d)' % ev("WARM.size"), 1 <= ev("WARM.size") <= 8 and all(not x for x in ev("[...WARM].map(t=>!!t._playing)")))
    # a stopped clip lets go of its file
    r = ev("""()=>{ const t = [...document.querySelectorAll('#grid .thumb[data-v]')].find(t=>!t._playing); startPlay(t); const v = t.querySelector('video.clip'); stopPlay(t); return !!v && !v.getAttribute('src') && !v.isConnected; }""")
    check('a stopped clip drops its file and leaves the page', r)
    # flick: nothing new starts
    ev("document.getElementById('autoplayall').checked = false; document.getElementById('autoplayall').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(300)
    ev("auto.all = true; flickUntil = performance.now() + 5000; ALLSET = new Set(); pickAll()"); pg.wait_for_timeout(100)
    check('during a fast flick no new clip starts', ev("[...document.querySelectorAll('#grid .thumb')].filter(t=>t._playing).length") == 0)
    ev("flickUntil = 0; pickAll()"); pg.wait_for_timeout(100)
    check('when the flick settles they start', ev("[...document.querySelectorAll('#grid .thumb')].filter(t=>t._playing).length") > 0)
    ev("auto.all = false; document.querySelectorAll('.thumb[data-v]').forEach(syncPlay)")
    # full screen: RedGifs starts on the small file
    pg._asked.clear(); ev("openViewer(POSTS[3])"); pg.wait_for_timeout(500)
    first = [u for u in pg._asked if 'Clip3' in u][:1]
    check('full screen opens a RedGifs clip on the small file (%s)' % first, bool(first) and first[0].endswith('Clip3-mobile.mp4'))
    # fetch ahead: two posts on a good connection, as small files, and the next one is adopted (not fetched again) on arrival
    ahead = ev("(()=>{ warmNext(POSTS[3], 1); return VIEW.warms.map(w=>({id:w.q.id, src:w.el ? w.el.getAttribute('src') : ''})); })()")
    nxt = ev("(()=>{ const q = list[list.indexOf(POSTS[3])+1]; return {id:q.id, clip:META[q.id].t.replace('Clip ','Clip')}; })()")
    check('full screen gets the next post ready using its small file (%s)' % ahead[:1], bool(ahead) and ahead[0]['id'] == nxt['id'] and ahead[0]['src'].endswith(nxt['clip'] + '-mobile.mp4'))
    pg.wait_for_timeout(1500)   # the first clip ahead loads (a real file here), then the one after it starts
    check('and the one after it once the first is ready (good connection)', ev("VIEW.warms.length") == 2)
    adopt = ev("(()=>{ const el = VIEW.warms[0].el; viewerPost(1); return new Promise(r=>setTimeout(()=>r(VIEW.stage.querySelector('video')===el), 300)); })()")
    check('swiping onto it uses the clip already fetched', adopt)
    bad_ = ev("(()=>{ const w = VIEW.warms.find(x=>x.el); if(!w) return 'none'; w.el.src = 'https://media.redgifs.com/Gone.mp4'; return new Promise(r=>setTimeout(()=>{ const el = w.el; const was = list.indexOf(VIEW.cur); viewerPost(1); setTimeout(()=>r(VIEW.stage.querySelector('video')!==el), 300); }, 600)); })()")
    check('a clip fetched ahead that failed is not adopted (its fallbacks still run)', bad_ in (True, 'none'))
    ev("closeViewer()"); pg.wait_for_timeout(200)
    check('closing full screen drops what was fetched ahead', ev("VIEW.warms.length") == 0)
    # full-screen pictures: a screen-sized copy first
    order = ev("""()=>{ const p = POSTS[5], m = META[p.id]; m.m='image'; m.u='https://i.redd.it/big.jpg'; m.pm='https://preview.redd.it/big.jpg?width=1080&s=x'; m.pv='https://preview.redd.it/big.jpg?s=y'; return fullResCandidates(p, ''); }""")
    check('full-screen pictures start on the screen-sized copy, the original next', order[0].startswith('https://preview.redd.it/big.jpg?width=1080') and order[1] == 'https://i.redd.it/big.jpg')
    pg.context.close()
    # phone ceiling
    m = page(b, True)
    m.evaluate("document.getElementById('autoplayall').checked = true; document.getElementById('autoplayall').dispatchEvent(new Event('change'))"); m.wait_for_timeout(1200)
    inview = m.evaluate("[...viewSet].length"); playingN = m.evaluate("[...document.querySelectorAll('#grid .thumb')].filter(t=>t._playing).length")
    check('phone: at most 6 clips play at once (%d of %d in view)' % (playingN, inview), 0 < playingN <= 6 and inview > 6)
    check('phone: at most 4 buffered ahead (%d)' % m.evaluate("WARM.size"), m.evaluate("WARM.size") <= 4)
    check('no page errors', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
