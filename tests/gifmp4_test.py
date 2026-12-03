"""A GIF tile takes its still from Reddit's small mp4 copy of the preview (m.ms) instead of downloading the whole animated GIF; when the mp4 fails the
GIF copies are used (frozen) as before; old cached GIF posts are looked up once more to learn the mp4. Run: python tests/gifmp4_test.py"""
import os, base64
from playwright.sync_api import sync_playwright
CLIP = open(os.path.join(os.path.dirname(__file__), 'fixtures', 'clip_audio.webm'), 'rb').read()
GIFB = base64.b64decode('R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7')
PAGE = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'site', 'index.html'))
bad = []
def check(n, ok):
    print(('PASS ' if ok else 'FAIL ') + n)
    if not ok: bad.append(n)
H = 'id,permalink,starred,updated,deleted\r\n'
ROWS = ''.join('g%05d,https://www.reddit.com/r/gifs/comments/g%05d/t/,0,1000,0\r\n' % (i, i) for i in range(6))
SEED = """async(t)=>{ await persistRec({id:'x',name:'x.csv',text:t,handle:null,updated:Date.now()}); await activate(await idbReq('csv','readonly',s=>s.get('x'))); for(const k in META) delete META[k]; startCsvMode();
  POSTS.forEach((p,i)=>{ META[p.id]={t:'Gif '+i,o:0,th:'https://external-preview.redd.it/G'+i+'.gif?width=320&format=png8&s=a',m:'gif',u:'https://i.imgur.com/G'+i+'.gif',v:'https://external-preview.redd.it/G'+i+'.gif?format=mp4&s=b',
     ms: i===1 ? 'https://external-preview.redd.it/G1.gif?width=320&format=mp4&s=dead' : 'https://external-preview.redd.it/G'+i+'.gif?width=320&format=mp4&s=c',n:0,s:0,a:'',c:1700000000+i,w:400,h:300}; });
  onMeta(POSTS); refresh(); }"""
errs = []
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1200, 'height': 900}); pg.on('pageerror', lambda e: errs.append(str(e)))
    asked = []
    def route(r):
        u = r.request.url
        if u.startswith(('file:', 'data:')): return r.continue_()
        asked.append(u)
        if 'format=mp4' in u and 's=dead' not in u: return r.fulfill(status=200, content_type='video/webm', body=CLIP)
        if 'format=png8' in u: return r.fulfill(status=200, content_type='image/gif', body=GIFB)
        return r.fulfill(status=404, body='')
    pg.route('**/*', route)
    pg.goto(PAGE); pg.wait_for_timeout(600); ev = pg.evaluate
    # slim keeps the small mp4 for a GIF preview and drops the animated blur copy
    sl = ev("""slim({id:'a',title:'t',url:'https://i.imgur.com/x.gif',preview:{images:[{source:{url:'https://external-preview.redd.it/x.gif?format=png8&amp;s=1',width:640,height:480},
      resolutions:[{url:'https://external-preview.redd.it/x.gif?width=108&amp;format=png8&amp;s=2',width:108},{url:'https://external-preview.redd.it/x.gif?width=320&amp;format=png8&amp;s=3',width:320}],
      variants:{mp4:{source:{url:'https://external-preview.redd.it/x.gif?format=mp4&amp;s=4'},resolutions:[{url:'https://external-preview.redd.it/x.gif?width=108&amp;format=mp4&amp;s=5',width:108},{url:'https://external-preview.redd.it/x.gif?width=320&amp;format=mp4&amp;s=6',width:320}]}}}]}})""")
    check('a GIF preview keeps its small mp4 (%s)' % sl.get('ms'), sl.get('ms') == 'https://external-preview.redd.it/x.gif?width=320&format=mp4&s=6')
    check('and no animated blur copy', not sl.get('lq'))
    st = ev("slim({id:'b',title:'t',url:'https://i.redd.it/x.jpg',preview:{images:[{source:{url:'https://preview.redd.it/x.jpg?s=1',width:640},resolutions:[{url:'https://preview.redd.it/x.jpg?width=108&s=2',width:108},{url:'https://preview.redd.it/x.jpg?width=320&s=3',width:320}]}]}})")
    check('a still picture is unchanged (no ms, blur copy kept)', 'ms' not in st or st['ms'] is None and st.get('lq'))
    ev(SEED, H + ROWS); pg.wait_for_timeout(2500)
    t0 = ev("(()=>{ const t = cardEls.get(POSTS[0].id).querySelector('.thumb'); const v = t.querySelector(':scope > video.still'); return {v:!!v, ready: !!v && v.classList.contains('ready'), src: v ? v.getAttribute('src') : ''}; })()")
    check('the GIF tile shows a still from the small mp4 (%s)' % t0, t0['v'] and t0['ready'] and 'format=mp4' in t0['src'])
    check('the animated GIF preview was not downloaded for it', not any('G0.gif?width=320&format=png8' in u for u in asked))
    t1 = ev("(()=>{ const t = cardEls.get(POSTS[1].id).querySelector('.thumb'); return {still: !!t.querySelector(':scope > video.still'), canvas: !!t.querySelector(':scope > canvas.still'), img: !!t.querySelector(':scope > img:not(.lq)')}; })()")
    check('when the mp4 fails the GIF copy is used, frozen (%s)' % t1, t1['canvas'] and not t1['still'])
    check('and the post is not marked broken', not ev("IMGFAIL && IMGFAIL[POSTS[1].id] ? true : false") if ev("typeof IMGFAIL!=='undefined'") else True)
    # old cached GIF posts (no ms) are looked up once more
    r = ev("""async()=>{ for(const p of POSTS){ delete META[p.id].ms; delete META[p.id].msTry; } const asked = []; const real = fetchBatch;
      fetchBatch = async ids => { asked.push(...ids); return ids.map(id=>({id, title:'Gif', url:'https://i.imgur.com/x.gif', preview:{images:[{source:{url:'https://external-preview.redd.it/x.gif?format=png8&s=1',width:640,height:480},
        resolutions:[{url:'https://external-preview.redd.it/x.gif?width=320&format=png8&s=3',width:320}], variants:{mp4:{resolutions:[{url:'https://external-preview.redd.it/x.gif?width=320&format=mp4&s=6',width:320}]}}}]}})); };
      loading = false; await loadAll(); const first = asked.length; asked.length = 0; loading = false; await loadAll(); fetchBatch = real;
      return {first, second: asked.length, ms: META[POSTS[0].id].ms}; }""")
    check('cached GIF posts without the mp4 are looked up once (%s)' % r, r['first'] == 6 and r['second'] == 0 and 'format=mp4' in (r['ms'] or ''))
    check('no page errors', not errs)
    b.close()
raise SystemExit(1 if bad else 0)
