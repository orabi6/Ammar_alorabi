"""صانع كاروسيل عمار العرابي. python3 tools/carousel.py slides.json OUT_DIR
slides.json: قائمة شرائح. الأولى غلاف والأخيرة ختام.
[{"title":"...","body":"...","swipe":"اسحب للتكملة"}, {"title":"...","body":"...","n":1}, ..., {"title":"...","body":"..."}]
نفس هوية الفيديو: خلفية داكنة وشريط تقدم وسطر الموقع والجوال. إضافات: "rows":[["اسم","قيمة"]] ، "items":["صح","!غلط"] ، "cta":true للشريحة الأخيرة.
المقاس 1080x1350. يفشل إذا فاض النص عن الشريحة: اختصر النص وأعد التشغيل."""
import glob,html,json,os,sys
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='file://'+R+'/assets/site/'
css=open(R+'/assets/site/site.css').read().split('/* Ammar')[0].replace('url(fonts/','url('+A+'fonts/')
S=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True); e=html.escape
def page(i,s,n):
    first=i==0
    num=f'<div class=n>{int(s["n"])}</div>' if s.get('n') else ''
    sw=f'<div class=sw>{e(s.get("swipe","اسحب للتكملة"))}</div>' if first else ''
    pic=f'<img class=ph src="{A}ammar.webp">' if first else ''
    ex=''
    if s.get('rows'): ex='<div class=rows>'+''.join(f'<div><span>{e(x[0])}</span><strong>{e(x[1])}</strong></div>' for x in s['rows'])+'</div>'
    if s.get('items'): ex='<div class=rows>'+''.join(f'<div><span><em>{"✕" if x[:1]=="!" else "✓"}</em> {e(x.lstrip("!"))}</span></div>' for x in s['items'])+'</div>'
    if s.get('cta'): ex='<div class=cta><div><small>واتساب</small><b dir=ltr>0502209062</b></div><div><small>موقعي</small><b dir=ltr>ammaradv.com</b></div></div>'
    body=f'<p>{e(s["body"])}</p>' if s.get('body') else ''
    return f'''<html dir=rtl lang=ar><meta charset=utf-8><style>{css}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;background:#14130f;color:#f5f1e6;padding:70px 90px 60px;display:flex;flex-direction:column;font:400 50px/1.6 Taj;position:relative;overflow:hidden}}
.top{{display:flex;justify-content:space-between;align-items:center;font:700 34px Taj;color:#c9c2b0;position:relative;z-index:2}}.top img{{height:84px}}
.prog{{height:6px;background:#2f2c22;border-radius:3px;margin-top:24px;position:relative;z-index:2;flex:none}}.prog i{{position:absolute;inset:0 0 0 auto;background:#c8a45c;border-radius:3px;width:{(i+1)/n*100}%}}
main{{flex:1;display:flex;flex-direction:column;justify-content:{"flex-end" if first else "center"};padding:{"0 0 50px" if first else "30px 0"}}}
.ph{{position:absolute;top:150px;right:0;left:0;width:1080px;height:680px;object-fit:cover;object-position:50% 10%;-webkit-mask-image:linear-gradient(transparent,#000 12%,#000 66%,transparent)}}
h1{{font:700 {92 if first else 84}px/1.35 Messiri;text-wrap:balance;position:relative}}p{{margin-top:26px;color:#c9c2b0}}
.n{{width:130px;height:130px;border-radius:50%;background:#c8a45c;color:#14130f;font:700 88px/138px Messiri;text-align:center;margin-bottom:40px}}.sw{{margin-top:20px;font:700 46px Taj;color:#c8a45c}}
.rows,.cta{{display:grid;gap:26px;margin-top:50px}}.rows div{{display:flex;justify-content:space-between;align-items:center;background:#211f18;border-radius:30px;padding:30px 40px;font:700 50px/1.35 Taj}}.rows strong{{font:700 58px/1.2 Messiri;color:#c8a45c}}.rows em{{font:700 52px/1 Taj;color:#c8a45c;margin-left:20px}}
.cta div{{background:#211f18;border-radius:40px;padding:36px 48px}}.cta div:first-child{{background:#c8a45c;color:#14130f}}.cta small{{display:block;font:700 42px Taj}}.cta b{{font:700 84px/1.25 Messiri}}
footer{{text-align:center;font:700 34px Taj;color:#b9ae94}}</style>
{pic}<div class=top><img src="{A}signature.webp"><span dir=ltr>@ammar.adv6</span></div><div class=prog><i></i></div><main>{num}<h1>{e(s["title"])}</h1>{body}{ex}{sw}</main><footer dir=ltr>ammaradv.com &nbsp;|&nbsp; 0502209062</footer></html>'''
with sync_playwright() as p:
    x=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')
    b=p.chromium.launch(**({'executable_path':x[0]} if x else {})); g=b.new_page(viewport={'width':1080,'height':1350})
    for i,s in enumerate(S):
        t=os.path.join(out,'_t.html'); open(t,'w').write(page(i,s,len(S))); g.goto('file://'+os.path.abspath(t)); g.wait_for_timeout(300)
        h=g.evaluate('document.documentElement.scrollHeight'); f=g.evaluate('document.querySelector("footer").getBoundingClientRect().bottom')
        assert h<=1350 and f<=1300, f'الشريحة {i+1}: النص طويل'
        g.screenshot(path=os.path.join(out,f'{i+1}.png'))
    os.remove(t)
