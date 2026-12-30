"""صانع فيديو عمار العرابي بصوته. python3 tools/video.py spec.json words.json voice.mp3 out.mp4 [--shots DIR]
المقاس 1080x1920، 30 لقطة بالثانية، والحركة مضبوطة على توقيت كلمات الصوت.
words.json: قائمة [{"text":"قبل","start":0.0,"end":0.24}, ...] كما يرجعها إلفن لابز.
spec.json: قائمة مشاهد بالترتيب، كل مشهد يبدأ عند أول كلمة من جملته:
  {"from": رقم الكلمة (من صفر), "title":"...", "screen":"shop|pay|call|chat|mail|lost|list", "n": رقم الخطوة اختياري}
المشهد الأخير list: عنوان الختام مع قائمة الفحص كاملة.
"""
import glob,html,json,os,subprocess,sys,tempfile
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='file://'+R+'/assets/site/'
css=open(R+'/assets/site/site.css').read().split('/* Ammar')[0].replace('url(fonts/','url('+A+'fonts/')
spec=json.load(open(sys.argv[1])); words=json.load(open(sys.argv[2])); audio,out=sys.argv[3],sys.argv[4]
shots=sys.argv[sys.argv.index('--shots')+1] if '--shots' in sys.argv else None
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio]))
END=dur+1.2; FPS=30
for s in spec: s['at']=0 if s is spec[0] else max(0,words[s['from']]['start']-.12)
for a,b in zip(spec,spec[1:]+[{'at':END+9}]): a['to']=b['at']
# كلمات الشاشة: مجموعات قصيرة تنتهي عند علامة وقف أو 4 كلمات
caps=[];g=[]
for w in words:
    g.append(w)
    if w['text'][-1] in '.،؟!؛' or w is words[-1]:
        k=-(-len(g)//5)  # جملة أطول من 5 كلمات تنقسم بالتساوي، فلا تبقى كلمة لحالها
        z=-(-len(g)//k); caps+=[g[i:i+z] for i in range(0,len(g),z)]; g=[]
caps=[{'t':' '.join(w['text'] for w in c).rstrip('،.'),'a':c[0]['start']} for c in caps]
e=html.escape
SC={
'shop':'<div class=bar></div><div class=pic></div><i class=l style="width:78%"></i><i class=l style="width:46%"></i><div class="btn tap">اطلب الآن</div>',
'pay':'<div class=bar></div><i class=l style="width:60%"></i><div class=field></div><div class=field></div><div class=field style="width:56%"></div><div class="btn tap">إتمام الدفع</div>',
'call':'<div class=round><svg viewBox="0 0 24 24"><path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></div><b>جاري الاتصال</b><div class="btn tap">اتصل بنا</div>',
'chat':'<div class=bar></div><p class="msg me">السلام عليكم، متوفر؟</p><p class="msg you">وعليكم السلام، إيه متوفر</p><div class="btn tap">أرسل</div>',
'mail':'<div class=bar></div><div class=field></div><i class=l style="width:88%"></i><i class=l style="width:70%"></i><i class=l style="width:80%"></i><div class="btn tap">أرسل البريد</div>',
'lost':'<div class=bar></div><div class=pic></div><b class=gone>طلع بدون ما يطلب</b>',
}
steps=[s for s in spec if s.get('n')]
def scene(i,s):
    if s['screen']=='list':
        body='<ol>'+''.join(f'<li><em>✓</em>{e(x["title"])}</li>' for x in steps if not x.get('sub'))+'</ol>'
    else: body=f'<div class=phone><div class=scr>{SC[s["screen"]]}<span class=ring></span></div></div>'
    n=f'<div class=n>{s["n"]}</div>' if s.get('n') else ''
    return f'<section data-i={i} class="{s["screen"]}"><div class=head>{n}<h1>{e(s["title"])}</h1></div>{body}</section>'
page=f'''<html dir=rtl lang=ar><meta charset=utf-8><style>{css}
*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1920px;background:#14130f;color:#f5f1e6;overflow:hidden;position:relative;font:400 44px/1.5 Taj}}
.top{{position:absolute;top:120px;right:90px;left:90px;display:flex;justify-content:space-between;align-items:center;font:700 34px Taj;color:#c9c2b0}}.top img{{height:84px}}
.prog{{position:absolute;top:236px;right:90px;left:90px;height:6px;background:#2f2c22;border-radius:3px}}.prog i{{position:absolute;inset:0 0 0 auto;background:#c8a45c;border-radius:3px;width:0}}
section{{position:absolute;inset:0;opacity:0}}
.head{{position:absolute;top:290px;right:90px;left:90px;height:250px;display:flex;gap:34px;align-items:center}}h1{{font:700 84px/1.32 Messiri;text-wrap:balance}}
.n{{flex:none;width:130px;height:130px;border-radius:50%;background:#c8a45c;color:#14130f;font:700 88px/138px Messiri;text-align:center}}
.phone{{position:absolute;top:570px;left:290px;width:500px;height:850px;border-radius:64px;background:#2b2820;padding:18px;box-shadow:0 0 0 3px #4a4534}}
.scr{{position:relative;width:100%;height:100%;border-radius:48px;background:#f5f1e6;color:#14130f;padding:56px 36px 40px;display:flex;flex-direction:column;gap:26px;overflow:hidden}}
.bar{{height:44px;width:60%;background:#d8d0bb;border-radius:22px;flex:none}}.pic{{height:300px;background:linear-gradient(160deg,#dcc99c,#c8a45c);border-radius:28px;flex:none}}
.l{{height:24px;background:#d8d0bb;border-radius:12px;flex:none}}.field{{height:86px;border:3px solid #d8d0bb;border-radius:20px;flex:none}}
.btn{{margin-top:auto;background:#14130f;color:#f5f1e6;border-radius:26px;font:700 42px/104px Taj;text-align:center;flex:none}}
.round{{width:210px;height:210px;border-radius:50%;background:#14130f;margin:60px auto 0;padding:58px;flex:none}}.round svg{{fill:#c8a45c;width:100%}}.scr b{{font:700 44px Taj;text-align:center}}
.msg{{padding:24px 28px;border-radius:26px;font:400 36px/1.45 Taj;max-width:88%}}.me{{background:#e6dbbd;align-self:flex-start}}.you{{background:#fff;align-self:flex-end}}
.gone{{margin:auto 0;color:#7d5f22;font-size:50px!important;line-height:1.4!important}}
.ring{{position:absolute;bottom:92px;left:50%;width:120px;height:120px;margin:0 0 -60px -60px;border-radius:50%;border:8px solid #c8a45c;opacity:0}}
ol{{list-style:none;padding:0;position:absolute;top:610px;right:90px;left:90px;display:grid;gap:30px}}li{{display:flex;align-items:center;gap:34px;background:#211f18;border-radius:30px;padding:34px 40px;font:700 56px/1.3 Taj}}li em{{font:700 60px/1 Taj;color:#c8a45c}}
.cap{{position:absolute;top:1450px;right:100px;left:100px;height:110px;display:flex;align-items:center;justify-content:center;text-align:center;font:700 56px/1.35 Taj}}
</style><div class=top><img src="{A}signature.webp"><span dir=ltr>@ammar.adv6</span></div><div class=prog><i></i></div>
{''.join(scene(i,s) for i,s in enumerate(spec))}<div class=cap></div>
<script>const S={json.dumps(spec,ensure_ascii=False)},C={json.dumps(caps,ensure_ascii=False)},END={END};
const cl=x=>Math.min(1,Math.max(0,x)),out=x=>1-Math.pow(1-cl(x),4),inn=x=>Math.pow(cl(x),4);
const E=[...document.querySelectorAll('section')],cap=document.querySelector('.cap'),pg=document.querySelector('.prog i');
window.seek=t=>{{pg.style.width=cl(t/END)*100+'%';
E.forEach((el,i)=>{{const s=S[i],first=i===0,a=first?1:out((t-s.at)/.4),z=inn((t-s.to+.2)/.2),on=t>=s.at-.001&&t<s.to;el.style.opacity=on?a*(1-z):0;if(!on)return;
const prev=S[i-1],same=prev&&prev.screen!=='list'&&s.screen!=='list';
el.querySelector('.head').style.transform=`translateX(${{(1-a)*60}}px)`;
const p=el.querySelector('.phone');if(p){{p.style.transform=same?'':`translateY(${{first?0:(1-a)*70}}px)`;
const r=el.querySelector('.ring'),b=el.querySelector('.tap'),k=(t-s.at-.75)/.55;if(b){{const d=cl(k)*(1-cl(k));b.style.transform=`scale(${{1-.22*d}})`;r.style.opacity=k>0&&k<1?1-k:0;r.style.transform=`scale(${{.5+2.2*out(k)}})`}}else r.style.opacity=0;
el.querySelectorAll('.msg').forEach((m,j)=>{{const q=out((t-s.at-.3-j*.95)/.35);m.style.opacity=q;m.style.transform=`translateY(${{(1-q)*24}}px)`}})}}
el.querySelectorAll('li').forEach((m,j)=>{{const q=out((t-s.at-.15-j*.12)/.4);m.style.opacity=q;m.style.transform=`translateX(${{(1-q)*60}}px)`}})}});
const last=S[S.length-1],c=C.filter(c=>c.a-.05<=t).pop();cap.textContent=c?c.t:'';}};
window.check=()=>{{const bad=[];document.querySelectorAll('.head').forEach(h=>{{const r=h.querySelector('h1').getBoundingClientRect();if(r.height>250)bad.push(h.innerText)}});C.forEach(c=>{{cap.textContent=c.t;if(cap.scrollHeight>165||cap.scrollWidth>890)bad.push(c.t)}});return bad}};</script></html>'''
tmp=tempfile.mkdtemp(); f=os.path.join(tmp,'v.html'); open(f,'w').write(page)
with sync_playwright() as p:
    x=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')
    b=p.chromium.launch(**({'executable_path':x[0]} if x else {})); g=b.new_page(viewport={'width':1080,'height':1920}); g.on('pageerror',lambda er:sys.exit(str(er)))
    g.goto('file://'+f); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500)
    bad=g.evaluate('check()'); assert not bad, f'نص طويل: {bad}'
    if shots:
        os.makedirs(shots,exist_ok=True)
        for i,s in enumerate(spec):
            g.evaluate(f"seek({min(s['at']+1.1,s['to']-.25)})"); g.screenshot(path=f'{shots}/{i}.png')
        sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',audio,'-map','0:v','-map','1:a','-af',f'loudnorm=I=-14:TP=-1.5:LRA=11,apad=pad_dur=2','-t',str(END),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(END*FPS)):
        g.evaluate(f'seek({i/FPS})'); ff.stdin.write(g.screenshot(type='jpeg',quality=95))
    ff.stdin.close(); assert ff.wait()==0
print(out,round(END,1))
