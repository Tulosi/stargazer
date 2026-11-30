"""Nov 2026 fixes: a background account sync keeps a shuffled feed shuffled (it used to re-open the list on Newest posts); deleted RedGifs clips are
found in the background and leave the feed before anyone reaches them, and full screen never steps onto one; card trays are built only where they
can be seen; full screen fetches the next post ahead. Run: python tests/speedpass_test.py (network mocked)"""
import os, json
from playwright.sync_api import sync_playwright
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
ACAO = {'access-control-allow-origin': '*'}
DEAD = {'deadclipone', 'deadcliptwo'}; ASKED = []
def route(r):
    u = r.request.url
    if u.startswith(('file:', 'data:')): return r.continue_()
    if 'api.redgifs.com/v2/auth/temporary' in u: return r.fulfill(status=200, content_type='application/json', headers=ACAO, body=json.dumps({'token': 't'}))
    if 'api.redgifs.com/v2/gifs?ids=' in u:
        from urllib.parse import unquote
        ids = unquote(u.split('ids=')[1]).split(','); ASKED.extend(ids)
        gifs = [{'id': i, 'hasAudio': False, 'width': 160, 'height': 90, 'duration': 9, 'urls': {'sd': 'https://media.redgifs.com/%s-mobile.mp4' % i, 'hd': 'https://media.redgifs.com/%s.mp4' % i}} for i in ids if i not in DEAD]
        return r.fulfill(status=200, content_type='application/json', headers=ACAO, body=json.dumps({'gifs': gifs}))
    return r.abort()
H = 'id,permalink,starred,updated,deleted\r\n'
ROWS = ''.join('p%05d,https://www.reddit.com/r/pics/comments/p%05d/t/,0,1000,0\r\n' % (i, i) for i in range(300))
GIF = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7'
with sync_playwright() as p:
    b = p.chromium.launch(); errs = []
    ctx = b.new_context(viewport={'width': 1200, 'height': 800}); pg = ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e))); pg.route('**/*', route)
    pg.goto(PAGE); pg.wait_for_timeout(700); ev = pg.evaluate
    ev("""async([t,g])=>{ await persistRec({id:'x',name:'x.csv',text:t,handle:null,updated:Date.now()}); await activate(await idbReq('csv','readonly',s=>s.get('x'))); for(const k in META) delete META[k]; startCsvMode();
      POSTS.forEach((p,i)=>{ META[p.id]={t:'Post '+i,o:0,th:g,m:'image',u:'https://i.redd.it/'+p.id+'.jpg',n:0,s:0,a:'',c:1700000000+i,w:400,h:300}; }); state.hideBroken=true; onMeta(POSTS); refresh(); }""", [H + ROWS, GIF])
    pg.wait_for_timeout(1200)
    # 1. a sync that brings in a change keeps the shuffle
    ev("document.getElementById('shufflebtn').click()"); pg.wait_for_timeout(300)
    seed = ev("state.seed"); top = ev("list.slice(0,20).map(p=>p.id)")
    ev("window.scrollTo(0, 1500)"); pg.wait_for_timeout(300); y = ev("scrollY")
    ev("""()=>{ const rows = ROWS.slice(), tombs = new Map(TOMBS); rows.push({id:'pnew01', perma:'https://www.reddit.com/r/pics/comments/pnew01/t/', starred:false, t:Date.now()});
      applyMerged({rows, tombs}, 'Synced from your account: 1 new.'); }""")
    pg.wait_for_timeout(400)
    check('after a sync with a change the feed is still shuffled (same seed, same order)', ev("state.sort") == 'random' and ev("state.seed") == seed and ev("list.filter(p=>p.id!=='pnew01').slice(0,20).map(p=>p.id)") == [t for t in top][:20])
    check('the new post arrived', ev("POSTS.some(p=>p.id==='pnew01')"))
    check('and the page did not jump back to the top', abs(ev("scrollY") - y) < 5)
    # 2. deleted RedGifs clips are found in the background and leave the feed
    ev("""()=>{ ['aliveclip','deadclipone','deadcliptwo','otherclip'].forEach((sl,k)=>{ const p = POSTS[10+k*5], m = META[p.id]; m.m='gif'; m.u='https://www.redgifs.com/watch/'+sl; m.th='https://media.redgifs.com/'+sl+'-poster.jpg'; delete m.rgDone; delete m.rgGone; p._rg = sl; }); state.sort='saved'; refresh(); }""")
    ASKED.clear(); ev("rgDirectOff = 0; rgBlockedUntil = 0; rgSweep()"); pg.wait_for_timeout(1500)
    check('the sweep waits in its own low-priority list, never in front of on-screen lookups', ev("rgQueue.length === 0 && rgLater.length >= 4") and not ASKED)
    pg.wait_for_timeout(9000)
    check('the background sweep asked RedGifs about every unchecked clip, in one go', {'aliveclip', 'deadclipone', 'deadcliptwo', 'otherclip'} <= set(ASKED))
    gone = ev("['deadclipone','deadcliptwo','aliveclip'].map(sl=>{ const p = POSTS.find(q=>(META[q.id]||{}).u==='https://www.redgifs.com/watch/'+sl); return !!(p && (META[p.id]||{}).rgGone); })")
    check('deleted clips are marked broken, live ones are not', gone == [True, True, False])
    check('with Hide broken media on, the deleted clips have left the feed', ev("!list.some(p=>(META[p.id]||{}).rgGone)"))
    ev("state.hideBroken = false; refresh()")
    check('full screen never steps onto a deleted clip (it is not viewable)', ev("POSTS.filter(p=>(META[p.id]||{}).rgGone).every(p=>!viewable(p))"))
    ev("const i = list.findIndex(p=>(META[p.id]||{}).rgGone); openViewer(list[i-1])"); pg.wait_for_timeout(400)
    ev("viewerPost(1)"); pg.wait_for_timeout(400)
    check('swiping on from the post before it skips it', not ev("(META[VIEW.cur.id]||{}).rgGone"))
    ev("closeViewer()"); pg.wait_for_timeout(300); ev("state.hideBroken = true; refresh()")
    # 3. trays: built only where they can be seen
    ev("document.body.classList.remove('cm-always','cm-collapsed'); document.body.classList.add('cm-hover'); window.scrollTo(0,0)"); pg.wait_for_timeout(300)
    ev("window.scrollTo(0, 4000)"); pg.wait_for_timeout(800)
    built = ev("[...document.querySelectorAll('#grid .card')].filter(c=>c._lzOn).length"); total = ev("document.querySelectorAll('#grid .card').length")
    check('Show on hover: trays are not built ahead for cards scrolled past (%d of %d)' % (built, total), built <= 24)
    c0 = ev("(()=>{ const c=[...cardView][0]; if(!c) return false; c.dispatchEvent(new PointerEvent('pointerover',{bubbles:true})); return !!c._lzOn; })()")
    check('hovering a card builds its tray', c0)
    ev("document.getElementById('cardmode').value='always'; document.getElementById('cardmode').dispatchEvent(new Event('change'))"); pg.wait_for_timeout(600)
    check('Show always: every card on screen has its tray', ev("[...cardView].every(c=>c._lzOn)"))
    # 4. full screen fetches the next post ahead
    ev("openViewer(list[3])"); pg.wait_for_timeout(1000)
    check('full screen fetches the next post ahead', ev("VIEW.warmFor === list[4] || (function(){ for(let j=4;j<list.length;j++) if(viewable(list[j])) return VIEW.warmFor===list[j]; })()"))
    ev("closeViewer()"); pg.wait_for_timeout(200)
    check('closing full screen drops the fetch-ahead', ev("!VIEW.warm && !VIEW.warmFor"))
    check('no page errors', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
