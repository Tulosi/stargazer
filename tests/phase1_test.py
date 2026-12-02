"""Audit 3, phase 1: imgur and RedGifs pictures load in the fast lane; one dead picture never holds a whole host back (only real pushback does);
Wayback fallbacks run in their own lane, two at a time; scrubbing keeps one seek in flight with the latest position winning; the card in focus is
picked the moment a scroll ends; ?perf shows an on-device speed readout. Run: python tests/phase1_test.py"""
import os
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    pg = b.new_page(viewport={'width': 1200, 'height': 800}); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:')) else r.abort())
    pg.goto(PAGE); pg.wait_for_timeout(600); ev = pg.evaluate
    check('imgur, RedGifs and Reddit pictures are in the fast lane; archives are not',
          ev("['i.imgur.com','media.redgifs.com','thumbs44.redgifs.com','i.redd.it','preview.redd.it'].every(h=>FASTIMG.test(h)) && !FASTIMG.test('web.archive.org') && !FASTIMG.test('arctic-shift.photon-reddit.com')"))
    check('more pictures load at once (10, up to 12)', ev("IMGQ.max") == 10 and ev("IMGQ.cap") == 12)
    ev("for(const k in HOSTPAUSE) delete HOSTPAUSE[k]; for(const k in HOSTSTAT) delete HOSTSTAT[k];")
    ev("noteImgOK('https://i.imgur.com/live1.jpg'); noteImgOK('https://i.imgur.com/live2.jpg'); noteImgFail('https://i.imgur.com/dead1.jpg')")
    check('one dead imgur picture does not hold imgur back', not ev("HOSTPAUSE['i.imgur.com'] > Date.now()"))
    check('so live imgur pictures keep their place in the line', ev("hostLast(['https://i.imgur.com/a.jpg','https://web.archive.org/x'])[0]") == 'https://i.imgur.com/a.jpg')
    ev("for(let i=0;i<8;i++) hostNote('https://slowhost.example/p'+i+'.jpg', false)")
    check('a host whose loads mostly fail is held back (real pushback)', ev("HOSTPAUSE['slowhost.example'] > Date.now()"))
    ev("for(let i=0;i<3;i++) hostNote('https://slowhost.example/ok'+i+'.jpg', true)")
    check('and let go again once it answers', not ev("HOSTPAUSE['slowhost.example']"))
    ev("window._ran = []; window._fin = []; for(let i=0;i<5;i++) archSlot(fin=>{ _ran.push(i); _fin.push(fin); })")
    check('Wayback fallbacks run two at a time in their own lane', ev("_ran.length") == 2 and ev("ARCHQ.active") == 2)
    ev("_fin[0]()")
    check('the next one starts when one finishes', ev("_ran.length") == 3)
    ev("_fin.slice(1).forEach(f=>f()); _fin.length = 0; while(ARCHQ.q.length || ARCHQ.active){ _fin.splice(0).forEach(f=>f()); if(!_fin.length) break; }")
    # smooth seeking: while a seek is in flight, only the latest position is kept; an exact seek on release
    r = ev("""()=>{ const L = {}; const v = {seeking:true, currentTime:0, set:[], addEventListener:(t,f)=>{ (L[t]=L[t]||[]).push(f); }, fastSeek(t){ this.set.push(['fast',t]); this.seeking = true; } };
      smoothSeek(v, 5); smoothSeek(v, 7); smoothSeek(v, 9); const queued = v._seekTo; v.seeking = false; (L.seeked||[]).forEach(f=>f());
      const afterSeeked = v.set.slice(); v.seeking = false; smoothSeek(v, 12, true); return {queued, afterSeeked, exact:v.currentTime}; }""")
    check('during a seek, later positions coalesce to the latest one', r['queued'] == 9 and r['afterSeeked'] == [['fast', 9]])
    check('release seeks exactly', r['exact'] == 12)
    # ?perf readout
    check('no speed readout without ?perf', not ev("!!document.getElementById('perfbox')"))
    pg.goto(PAGE + '?perf'); pg.wait_for_timeout(800)
    check('?perf shows the speed readout', ev("!!document.getElementById('perfbox')") and 'first screen' in ev("document.getElementById('perfbox').innerText"))
    check('no page errors', not errs)
    # focus picked when a scroll ends (phone)
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, has_touch=True, is_mobile=True); m = ctx.new_page(); m.on('pageerror', lambda e: errs.append(str(e)))
    m.route('**/*', lambda r: r.continue_() if r.request.url.startswith(('file:', 'data:')) else r.abort())
    m.goto(PAGE); m.wait_for_timeout(600); m.evaluate("openSample()"); m.wait_for_timeout(900)
    m.evaluate("window.scrollTo(0, 700)"); m.wait_for_timeout(30)
    got = m.evaluate("()=>{ const before = focusCard; dispatchEvent(new Event('scrollend')); return !!focusCard && cardView.has(focusCard); }")
    check('on a phone the card in focus is picked as soon as the scroll ends', got)
    check('no page errors on the phone either', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
