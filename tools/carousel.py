"""صانع كاروسيل عمار العرابي. python3 tools/carousel.py slides.json OUT_DIR
slides.json: قائمة شرائح. الأولى غلاف والأخيرة ختام.
[{"title":"...","body":"...","swipe":"اسحب للتكملة"}, {"title":"...","body":"...","n":1}, ..., {"title":"...","body":"..."}]
المقاس 1080x1350. يفشل إذا فاض النص عن الشريحة: اختصر النص وأعد التشغيل."""
import glob,html,json,os,sys
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='file://'+R+'/assets/site/'
css=open(R+'/assets/site/site.css').read().split('/* Ammar')[0].replace('url(fonts/','url('+A+'fonts/')
S=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True); e=html.escape
def page(i,s,n):
    first=i==0; dark=first or i==n-1
    bg,fg=('#14130f','#f5f1e6') if dark else ('#f5f1e6','#14130f')
    num=f'<div class=n>{int(s["n"])}</div>' if s.get('n') else ''
    sw=f'<div class=sw>{e(s.get("swipe","اسحب للتكملة"))}</div>' if first else ''
    pic=f'<img class=ph src="{A}ammar.webp">' if first else ''
    sig=f'<img src="{A}signature.webp" style="height:92px;{"" if dark else "filter:brightness(0) opacity(.85)"}">'
    return f'''<html dir=rtl lang=ar><meta charset=utf-8><style>{css}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;background:{bg};color:{fg};padding:{"640px" if first else "110px"} 90px 70px;display:flex;flex-direction:column;font:400 48px/1.65 Taj;position:relative;overflow:hidden}}
.ph{{position:absolute;inset:0 0 auto 0;width:1080px;height:660px;object-fit:cover;object-position:50% 12%;-webkit-mask-image:linear-gradient(#000 72%,transparent)}}
h1{{font:700 {96 if first else 92}px/1.35 Messiri;text-wrap:balance;position:relative}}p{{margin-top:26px;color:{"#c9c2b0" if dark else "#5b5545"}}}
.n{{font:700 250px/1.05 Messiri;color:#7d5f22;margin-bottom:30px}}.sw{{margin-top:24px;font:700 46px Taj;color:#c8a45c}}
footer{{margin-top:auto;display:flex;justify-content:space-between;align-items:center;font:700 38px Taj}}</style>
{pic}{num}<h1>{e(s["title"])}</h1><p>{e(s.get("body",""))}</p>{sw}<footer>{sig}<span dir=ltr style="text-align:right;line-height:1.35">@ammar.adv6<br><small style="font-size:28px;opacity:.75">ammaradv.com | 0502209062</small></span></footer></html>'''
with sync_playwright() as p:
    x=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')
    b=p.chromium.launch(**({'executable_path':x[0]} if x else {})); g=b.new_page(viewport={'width':1080,'height':1350})
    for i,s in enumerate(S):
        t=os.path.join(out,'_t.html'); open(t,'w').write(page(i,s,len(S))); g.goto('file://'+os.path.abspath(t)); g.wait_for_timeout(300)
        h=g.evaluate('document.documentElement.scrollHeight'); f=g.evaluate('document.querySelector("footer").getBoundingClientRect().bottom')
        assert h<=1350 and f<=1285, f'الشريحة {i+1}: النص طويل'
        g.screenshot(path=os.path.join(out,f'{i+1}.png'))
    os.remove(t)
