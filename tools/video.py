"""صانع فيديو عمار العرابي بصوته. python3 tools/video.py spec.json words.json voice.mp3 out.mp4 [--shots DIR]
المقاس 1080x1920، 30 لقطة بالثانية، والحركة مضبوطة على توقيت كلمات الصوت.
words.json: قائمة [{"text":"قبل","start":0.0,"end":0.24}, ...] كما يرجعها إلفن لابز.
spec.json: قائمة مشاهد بالترتيب، كل مشهد يبدأ عند أول كلمة من جملته:
  {"from": رقم الكلمة (من صفر), "title":"...", "screen":"shop|pay|call|chat|mail|lost|list", "n": رقم الخطوة اختياري}
المشهد الأخير list: عنوان الختام مع قائمة الفحص كاملة.
from تقبل رقم الكلمة أو أول كلمات الجملة كما نطقت ("متجر عطور"). شاشات إضافية، و w فيها كلمة يظهر عندها العنصر:
  rows: {"rows":[["صرف الإعلان","30,654","w"],...]} ، ticks: {"items":[["هدف المبيعات","w"],...]} ، num: {"big":"30,654","sub":"ريال"}
  vs: {"opts":[["ناس تشوف","w"],["ناس تشتري","w"]]} ، bars: {"bars":[["تكلفة الطلب",100],["ربحك",60]]}
  photo: {"kind":"plain|grid|hand|use|close|window|ramadan"} ، orders ، chat مع {"msgs":[["me","نص","w"],["you","نص","w"]]} ، shop مع {"btn":"ترويج"}
  cta: خاتمة التواصل (واتساب والموقع)، تنضاف بروحها مع --cta DIR فيه voice.mp3 و words.json لجملة الختام، و title.txt اختياري لعنوان الختام (للصالونات: كلّميني، وأساعدك).
  me: صورة عمار {"img":"ammar.webp","zoom":1.0} ، rev: تقييم حقيقي {"card":"ملف","zoomed":"ملف"} (اسم العميل مغبّش قبل) ، stars: {"big":"4.95","sub":"..."} ، logos: {"logos":[["snap.webp","كلمة الظهور","الاسم"],...]}
  coins: مقارنة ريال الإعلان بمبيعاته، شريطين يكبرون، و max أكبر قيمة على الشريط {"v":3.8,"sub":"ريال مبيعات"} ، chart: خط يطلع {"a":3.8,"b":9.3,"la":"نوفمبر","lb":"ديسمبر"}
  live: طلبات تنزل على الجوال والعدادات تزيد {"rows":[["الطلبات","162","w"],["المبيعات","41,694","w"]]}
  كل رقم في num و rows و bars و stars و live يعدّ من الصفر لحاله. nocount:true يوقف العدّ للمشهد.
  note: سطر صغير للمصدر تحت الشاشة.
"""
import glob,html,json,os,subprocess,sys,tempfile
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A='file://'+R+'/assets/site/'
css=open(R+'/assets/site/site.css').read().split('/* Ammar')[0].replace('url(fonts/','url('+A+'fonts/')
spec=json.load(open(sys.argv[1])); words=json.load(open(sys.argv[2]))
_hk=str.maketrans('','','\u064b\u064c\u064d\u064e\u064f\u0650\u0652')  # الحركات للنطق فقط، وما تظهر على الشاشة
for w in words: w['text']=w['text'].translate(_hk)
audio,out=sys.argv[3],sys.argv[4]
shots=sys.argv[sys.argv.index('--shots')+1] if '--shots' in sys.argv else None
if '--cta' in sys.argv:  # يلصق جملة الختام بعد التعليق
    C=sys.argv[sys.argv.index('--cta')+1]; gap=.45
    L=lambda f:float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    d0=L(audio)+gap; mix=os.path.join(tempfile.mkdtemp(),'mix.wav')
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',audio,'-i',C+'/voice.mp3','-filter_complex',f'[0:a]aresample=44100,apad=pad_dur={gap}[a];[1:a]aresample=44100[b];[a][b]concat=n=2:v=0:a=1',mix],check=True)
    spec.append({'from':len(words),'title':open(C+'/title.txt').read().strip() if os.path.exists(C+'/title.txt') else 'كلّمني، وأساعدك','screen':'cta'})
    words+=[{'text':w['text'],'start':w['start']+d0,'end':w['end']+d0} for w in json.load(open(C+'/words.json'))]; audio=mix
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',audio]))
END=dur+1.2; FPS=30
_n=lambda x:x.strip('.،؟!:؛')
def find(ph,a):
    q=[_n(x) for x in ph.split()]
    for i in range(a,len(words)):
        if [_n(w['text']) for w in words[i:i+len(q)]]==q: return i
    sys.exit('ما لقيت: '+ph)
_c=0
for s in spec:
    if isinstance(s['from'],str): s['from']=find(s['from'],_c)
    _c=s['from']
def wt(s,w): return words[find(w,s['from'])]['start'] if w else -1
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
MUG='<path d="M70 60h150v150a34 34 0 0 1-34 34h-82a34 34 0 0 1-34-34z" fill="#c8a45c"/><path d="M220 92h22a36 36 0 0 1 36 36v20a36 36 0 0 1-36 36h-22" fill="none" stroke="#c8a45c" stroke-width="20"/><path d="M70 60h150v22H70z" fill="#a8843f"/>'
def svg(k):
    g={'plain':f'<rect width="400" height="480" fill="#fff"/><g transform="translate(40 90)">{MUG}</g>',
    'hand':f'<rect width="400" height="480" fill="#e6dbbd"/><path d="M400 250 L300 215 Q250 200 215 232 L190 262 L230 400 L400 430z" fill="#b98c62"/><g transform="translate(20 90)">{MUG}</g>'+''.join(f'<rect x="{128+i*4}" y="{186+i*38}" width="150" height="32" rx="16" fill="#cfa277"/>' for i in range(4)),
    'use':f'<rect width="400" height="480" fill="#dcc99c"/><rect y="330" width="400" height="150" fill="#8a6a35"/><g transform="translate(40 90)">{MUG}</g><path d="M130 120q-20-26 0-50t0-50M185 120q-20-26 0-50t0-50" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round"/><rect x="300" y="290" width="80" height="44" rx="6" fill="#f5f1e6"/>',
    'close':f'<rect width="400" height="480" fill="#a8843f"/><g stroke="#c8a45c" stroke-width="9">'+''.join(f'<path d="M0 {i*30}h400"/>' for i in range(17))+'</g><circle cx="210" cy="230" r="120" fill="#dcc99c" stroke="#14130f" stroke-width="14"/><g stroke="#a8843f" stroke-width="12"><path d="M130 190h160M116 230h188M130 270h160"/></g><path d="M296 318l74 84" stroke="#14130f" stroke-width="26" stroke-linecap="round"/>',
    'ramadan':'<rect width="400" height="480" fill="#2b2618"/><circle cx="235" cy="160" r="92" fill="#dcc99c"/><circle cx="272" cy="136" r="80" fill="#2b2618"/><g fill="#dcc99c"><circle cx="90" cy="90" r="6"/><circle cx="330" cy="70" r="5"/><circle cx="120" cy="230" r="5"/><circle cx="345" cy="250" r="6"/></g><path d="M130 0v285" stroke="#c8a45c" stroke-width="5"/><path d="M98 318l32-34 32 34z" fill="#c8a45c"/><rect x="92" y="318" width="76" height="96" rx="10" fill="#f5e3ae" stroke="#c8a45c" stroke-width="9"/><path d="M130 318v96M92 366h76" stroke="#c8a45c" stroke-width="6"/><path d="M84 414h92l-12 22H96z" fill="#c8a45c"/>',
    'window':f'<rect width="400" height="480" fill="#e6dbbd"/><rect x="40" y="30" width="190" height="230" fill="#fff" stroke="#8a6a35" stroke-width="12"/><path d="M135 30v230M40 145h190" stroke="#8a6a35" stroke-width="10"/><path d="M230 60L400 330V480H150L60 260z" fill="#fff" opacity=".45"/><rect y="390" width="400" height="90" fill="#8a6a35"/><g transform="translate(70 190) scale(.84)">{MUG}</g>'}[k]
    return f'<svg viewBox="0 0 400 480" preserveAspectRatio="xMidYMid slice">{g}</svg>'
STAR='''<svg class=sr viewBox="0 0 24 24"><path d="M12 2l3 6.700 7.200.8-5.400 4.900 1.500 7.200L12 18l-6.300 3.600 1.500-7.200L1.800 9.500 9 8.700z"/></svg>'''
NP={'coins','chart','live','me','rev','stars','logos','cta','rows','ticks','num','vs','bars','list'}
steps=[s for s in spec if s.get('n')]
def scene(i,s):
    if s['screen']=='list':
        body='<ol>'+''.join(f'<li><em>✓</em>{e(x["title"])}</li>' for x in steps if not x.get('sub'))+'</ol>'
    elif s['screen']=='rows': body='<div class=rows>'+''.join(f'<div class=st data-w={wt(s,(x+[None])[2])}><span>{e(x[0])}</span><strong>{e(x[1])}</strong></div>' for x in s['rows'])+'</div>'
    elif s['screen']=='ticks': body='<ol>'+''.join(f'<li class=st data-w={wt(s,(x+[None])[1])}><em>✓</em>{e(x[0])}</li>' for x in s['items'])+'</ol>'
    elif s['screen']=='cta': body='<div class=cta><div class=st data-w=-1><svg viewBox="0 0 24 24"><path d="M4 3h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10l-5 4v-4H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/></svg><p>واتساب<b dir=ltr>0502209062</b></p></div><div class=st data-w=-1><svg viewBox="0 0 24 24"><path d="M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm7 9h-3a15 15 0 0 0-1.300-5.500A8 8 0 0 1 19 11zM12 4c.9 1.200 1.800 3.500 2 7h-4c.2-3.500 1.100-5.800 2-7zM9.300 5.500A15 15 0 0 0 8 11H5a8 8 0 0 1 4.300-5.500zM5 13h3a15 15 0 0 0 1.300 5.500A8 8 0 0 1 5 13zm7 7c-.9-1.200-1.800-3.500-2-7h4c-.2 3.500-1.100 5.800-2 7zm2.700-1.500A15 15 0 0 0 16 13h3a8 8 0 0 1-4.300 5.500z"/></svg><p>موقعي<b dir=ltr>ammaradv.com</b></p></div></div>'
    elif s['screen']=='me': body=f'<div class=me1><img data-z="{s.get("zoom",1)}" data-oy="{s.get("oy",18)}" src="{A+s["img"]}"></div>'
    elif s['screen']=='rev': body=f'<div class=rev><img class=rc src="file://{os.path.abspath(s["card"])}"><div class="rz st" data-w={wt(s,s.get("w"))}><img src="file://{os.path.abspath(s["zoomed"])}"></div><div class=srs>{STAR*5}</div></div>'
    elif s['screen']=='stars': body=f'<div class="num sn"><div class=srs>{STAR*5}</div><strong class=st data-w=-1 dir=ltr>{e(s["big"])}</strong><span>{e(s["sub"])}</span></div>'
    elif s['screen']=='logos': body='<div class="lg'+(' wide' if s.get('wide') else '')+'">'+''.join(f'<div class=st data-w={wt(s,(x+[None])[1])}><img src="{A+x[0]}">{"<b>"+e(x[2])+"</b>" if len(x)>2 else ""}</div>' for x in s['logos'])+'</div>'
    elif s['screen']=='coins':
        v=float(s['v']); M=float(s.get('max',9.3)); U=100/M
        AD='<path d="M3 10v4h3l9 5V5L6 10z"/><path d="M18 8.500c1.600 1.800 1.600 5.200 0 7M20.500 6c3 3 3 9 0 12" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linecap="round"/>'
        BG='<path d="M5 8h14l1.200 13H3.800z"/><path d="M8.500 10V7a3.500 3.500 0 0 1 7 0v3" fill="none" stroke="currentColor" stroke-width="1.800" stroke-linecap="round"/>'
        lane=lambda ic,lab,val,big:f'<div class="ln1 {"big" if big else ""}"><div class=lt><i><svg viewBox="0 0 24 24">{ic}</svg></i><span>{e(lab)}</span><strong class=ct>{val}</strong></div><div class=tr><div class=fl data-w="{float(val)*U:.2f}" data-d="{.9 if big else .15}"><u style="background-size:{100/float(val):.3f}% 100%"></u></div></div></div>'
        body='<div class=ratio>'+lane(AD,'ريال إعلان','1',0)+lane(BG,s['sub'],s['v'],1)+'</div>'
    elif s['screen']=='chart':
        body=f'<div class=chart><svg viewBox="0 0 900 640"><g stroke="#2f2c22" stroke-width="3"><path d="M40 140H860M40 300H860M40 460H860"/></g><path d="M40 600H860" stroke="#4a4534" stroke-width="5"/><path class=ar2 d="M90 {600-s["a"]*50} C330 {600-s["a"]*50+10} 430 {600-s["a"]*46-40} 560 {600-(s["a"]+s["b"])*25} S740 {600-s["b"]*50} 810 {600-s["b"]*50} V600 H90Z" fill="#c8a45c" opacity=".14"/><path class=ln d="M90 {600-s["a"]*50} C330 {600-s["a"]*50+10} 430 {600-s["a"]*46-40} 560 {600-(s["a"]+s["b"])*25} S740 {600-s["b"]*50} 810 {600-s["b"]*50}" fill="none" stroke="#c8a45c" stroke-width="14" stroke-linecap="round"/><circle class=dt r="22" fill="#f5f1e6" stroke="#c8a45c" stroke-width="10"/></svg><b class=bub data-a={s["a"]} data-b={s["b"]}></b><div class=ax><span>{e(s["lb"])}</span><span>{e(s["la"])}</span></div></div>'
    elif s['screen']=='live':
        body='<div class=live><div class="phone lp"><div class=scr><div class=bar></div><div class=feed>'+''.join(f'<div class=ord><em>✓</em><span>طلب جديد</span></div>' for _ in range(40))+'</div><span class=ring></span></div></div><div class=lr>'+''.join(f'<div class=st data-w={wt(s,(x+[None])[2])}><span>{e(x[0])}</span><strong class=ct>{e(x[1])}</strong></div>' for x in s['rows'])+'</div></div>'
    elif s['screen']=='num': body=f'<div class=num><strong class=st data-w=-1 dir=ltr>{e(s["big"])}</strong><span>{e(s["sub"])}</span></div>'
    elif s['screen']=='vs': body='<div class=vs>'+''.join(f'<div class=op data-w={wt(s,(x+[None])[1])}>{e(x[0])}</div>' for x in s['opts'])+'</div>'
    elif s['screen']=='bars': body='<div class=bars>'+''.join(f'<div><i data-h={h}></i><b>{e(t)}</b></div>' for t,h in s['bars'])+'</div>'
    elif s['screen'] in('photo','orders','chat','shop') and (s['screen'] in('photo','orders') or s.get('msgs') or s.get('btn')):
        k=s['screen']
        if k=='photo': inn='<div class=ph>'+(f'<div class=gr>{svg("plain")*4}</div>' if s['kind']=='grid' else svg(s['kind']))+'</div>'
        elif k=='orders': inn='<div class=bar></div>'+''.join(f'<div class="ord st" data-w=-1><em></em><span>طلب جديد</span></div>' for _ in range(4))
        elif k=='chat': inn='<div class=bar></div>'+''.join(f'<p class="msg st {m[0]}" data-w={wt(s,(m+[None])[2])}>{e(m[1])}</p>' for m in s['msgs'])
        else: inn=SC['shop'].replace('اطلب الآن',e(s['btn']))
        body=f'<div class=phone><div class=scr>{inn}<span class=ring></span></div></div>'
    else: body=f'<div class=phone><div class=scr>{SC[s["screen"]]}<span class=ring></span></div></div>'
    n=f'<div class=n>{s["n"]}</div>' if s.get('n') else ''
    nt=f'<div class=note>{e(s["note"])}</div>' if s.get('note') else ''
    return f'<section data-i={i}{' data-nc' if s.get('nocount') else ''}><div class=head>{n}<h1>{e(s["title"])}</h1></div>{body}{nt}</section>'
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
.rows{{position:absolute;top:620px;right:90px;left:90px;display:grid;gap:30px}}.rows div{{display:flex;justify-content:space-between;align-items:center;background:#211f18;border-radius:30px;padding:34px 44px;font:700 54px/1.3 Taj}}.rows strong{{font:700 60px/1.2 Messiri;color:#c8a45c}}
.num{{position:absolute;top:720px;right:60px;left:60px;text-align:center}}.num strong{{display:block;font:700 250px/1.15 Messiri;color:#c8a45c}}.num span{{font:700 64px Taj}}
.vs{{position:absolute;top:660px;right:90px;left:90px;display:grid;grid-template-columns:1fr 1fr;gap:36px}}.op{{height:520px;border-radius:44px;background:#211f18;border:6px solid #3a362a;display:flex;align-items:center;justify-content:center;text-align:center;padding:30px;font:700 72px/1.35 Messiri}}
.bars{{position:absolute;top:600px;right:150px;left:150px;height:780px;display:grid;grid-template-columns:1fr 1fr;gap:110px}}.bars div{{display:flex;flex-direction:column;justify-content:flex-end;text-align:center;gap:24px}}.bars i{{background:#4a4534;border-radius:26px 26px 0 0}}.bars div:first-child i{{background:#c8a45c}}.bars b{{font:700 50px/1.3 Taj;height:130px}}.msg.st{{font-size:48px;max-width:94%;padding:30px 34px}}
.ph{{position:absolute;inset:0;background:#f5f1e6}}.ph>svg{{width:100%;height:100%}}.gr{{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding:12px;height:100%}}.gr svg{{width:100%;height:100%;border-radius:24px}}
.ord{{display:flex;align-items:center;gap:24px;background:#fff;border-radius:26px;padding:26px;font:700 40px Taj}}.ord em{{width:64px;height:64px;border-radius:18px;background:#c8a45c}}
.me1{{position:absolute;top:570px;right:190px;left:190px;height:850px;border-radius:64px;overflow:hidden;box-shadow:0 0 0 5px #c8a45c}}.me1 img{{width:100%;height:100%;object-fit:cover;object-position:50% 20%}}
.rev{{position:absolute;top:600px;right:60px;left:60px}}.rev img{{display:block;width:100%}}.rc{{border-radius:30px}}.rz{{margin-top:44px;border:5px solid #c8a45c;border-radius:30px;overflow:hidden;background:#313131}}.srs{{display:flex;justify-content:center;gap:30px;margin-top:64px;direction:rtl}}.sr{{width:120px;fill:#c8a45c}}.sn .srs{{margin:-60px 0 40px}}
.lg{{position:absolute;top:620px;right:90px;left:90px;display:grid;grid-template-columns:1fr 1fr;gap:36px}}.lg div{{height:330px;border-radius:44px;background:#f5f1e6;display:flex;align-items:center;justify-content:center;overflow:hidden}}.lg{{top:600px}}.lg div{{height:390px;background:#211f18}}.lg img{{width:100%;height:100%;object-fit:cover;object-position:50% 20%}}.lg div{{position:relative}}.lg b{{position:absolute;bottom:22px;right:22px;background:#14130f;color:#f5f1e6;border-radius:20px;padding:10px 26px 4px;font:700 42px/1.4 Taj}}.lg.wide{{grid-template-columns:1fr}}
.coins{{position:absolute;top:580px;right:60px;left:60px;text-align:center}}.co{{display:inline-flex;align-items:center;justify-content:center;width:150px;height:150px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ecd79a,#c8a45c 55%,#9a7a38);box-shadow:inset 0 0 0 9px #b08d48,0 10px 24px #0008;color:#4a3710;font:700 42px/1 Taj;padding-top:8px}}.sm .co{{width:118px;height:118px;font-size:34px}}.sm .ar{{font-size:64px}}.sm .cs{{gap:16px 24px;padding:0 90px}}.sm .cv{{margin-top:12px}}.sm .cv strong{{font-size:160px}}.c1{{display:flex;align-items:center;justify-content:center;gap:30px}}.c1 p{{font:700 56px Taj}}.ar{{font:700 84px/1.15 Taj;color:#c8a45c}}.cs{{display:flex;flex-wrap:wrap;justify-content:center;gap:20px}}.cv{{margin-top:26px}}.cv strong{{display:block;font:700 190px/1.1 Messiri;color:#c8a45c}}.cv span{{font:700 52px Taj}}
.ratio{{position:absolute;top:620px;right:90px;left:90px;display:grid;gap:70px}}.lt{{display:flex;align-items:center;gap:28px;margin-bottom:26px}}.lt i{{width:110px;height:110px;border-radius:32px;background:#211f18;color:#c8a45c;padding:24px;flex:none}}.lt svg{{width:100%;fill:currentColor;display:block;overflow:visible}}.lt span{{font:700 54px Taj;flex:1}}.lt strong{{font:700 96px/1 Messiri;color:#c9c2b0}}.big .lt i{{background:#c8a45c;color:#14130f}}.big .lt strong{{font-size:190px;color:#c8a45c}}.tr{{height:96px;border-radius:30px;background:#1c1a14;overflow:hidden;position:relative}}.big .tr{{height:150px;border-radius:40px}}.fl{{position:absolute;inset:0 0 0 auto;width:0;border-radius:inherit;background:#6b624a;overflow:hidden}}.big .fl{{background:linear-gradient(270deg,#a8843f,#c8a45c 60%,#ecd79a)}}.fl u{{position:absolute;inset:0;background-image:linear-gradient(90deg,#14130f66 0 4px,transparent 4px);background-position:right;text-decoration:none}}
.chart{{position:absolute;top:600px;right:90px;left:90px}}.chart svg{{width:100%;overflow:visible}}.bub{{position:absolute;background:#c8a45c;color:#14130f;border-radius:30px;padding:14px 30px 4px;font:700 84px/1.2 Messiri;transform:translate(-50%,-135%)}}.ax{{display:flex;flex-direction:row;justify-content:space-between;font:700 44px Taj;color:#c9c2b0;margin-top:14px;padding:0 20px}}
.live .lp{{top:580px;left:90px;width:400px;height:770px}}.live .scr{{padding:40px 24px}}.feed{{position:relative;display:grid;gap:18px;will-change:transform}}.feed .ord{{height:118px;padding:20px;font-size:34px;gap:16px}}.feed em{{font:700 36px/64px Taj;text-align:center;color:#14130f;flex:none}}.lr{{position:absolute;top:640px;right:90px;width:440px;display:grid;gap:34px}}.lr div{{background:#211f18;border-radius:36px;padding:30px 36px}}.lr span{{display:block;font:700 46px Taj;color:#c9c2b0}}.lr strong{{font:700 104px/1.2 Messiri;color:#c8a45c}}
.glow{{position:absolute;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,#c8a45c22,transparent 65%)}}
.cta{{position:absolute;top:640px;right:90px;left:90px;display:grid;gap:44px}}.cta>div{{display:flex;align-items:center;gap:44px;background:#c8a45c;color:#14130f;border-radius:44px;padding:52px 56px}}.cta>div+div{{background:#211f18;color:#f5f1e6}}.cta svg{{width:130px;flex:none;fill:currentColor}}.cta p{{font:700 46px/1.4 Taj}}.cta b{{display:block;font:700 92px/1.25 Messiri}}
.foot{{position:absolute;top:1590px;right:0;left:0;text-align:center;font:700 34px Taj;color:#b9ae94;letter-spacing:0}}
.note{{position:absolute;top:1385px;right:90px;left:90px;text-align:center;font:400 32px Taj;color:#a79f8b}}
.cap{{position:absolute;top:1450px;right:100px;left:100px;height:110px;display:flex;align-items:center;justify-content:center;text-align:center;font:700 56px/1.35 Taj}}
</style><div style="position:absolute;inset:0;overflow:hidden;contain:strict"><div class=glow></div></div><div class=top><img src="{A}signature.webp"><span dir=ltr>@ammar.adv6</span></div><div class=prog><i></i></div>
{''.join(scene(i,s) for i,s in enumerate(spec))}<div class=cap></div><div class=foot dir=ltr>ammaradv.com &nbsp;|&nbsp; 0502209062</div>
<script>const S={json.dumps(spec,ensure_ascii=False)},C={json.dumps(caps,ensure_ascii=False)},END={END};
const cl=x=>Math.min(1,Math.max(0,x)),out=x=>1-Math.pow(1-cl(x),4),inn=x=>Math.pow(cl(x),4);
const E=[...document.querySelectorAll('section')],cap=document.querySelector('.cap'),pg=document.querySelector('.prog i');
const NP={json.dumps(sorted(NP))};
const fm=(x,d)=>x.toLocaleString('en-US',{{minimumFractionDigits:d,maximumFractionDigits:d}});
document.querySelectorAll('section:not([data-nc])').forEach(s=>s.querySelectorAll('.num strong,.rows strong,.bars b,.ct').forEach(m=>{{const x=m.textContent.match(/\\d[\\d,]*(\\.\\d+)?/);if(x){{m.dataset.full=m.textContent;m.classList.add('cnt');m.style.fontVariantNumeric='tabular-nums'}}}}));
const count=(m,q)=>{{m.textContent=q>=1?m.dataset.full:m.dataset.full.replace(/\\d[\\d,]*(\\.\\d+)?/,x=>{{const d=(x.split('.')[1]||'').length;return fm(+x.replace(/,/g,'')*q,d)}})}};
const gl=document.querySelector('.glow');
window.seek=t=>{{gl.style.left=90+260*Math.sin(t/3.1)+'px';gl.style.top=520+300*Math.cos(t/2.3)+'px';pg.style.width=cl(t/END)*100+'%';
E.forEach((el,i)=>{{const s=S[i],first=i===0,a=first?1:out((t-s.at)/.4),z=inn((t-s.to+.2)/.2),on=t>=s.at-.001&&t<s.to;el.style.opacity=on?a*(1-z):0;if(!on)return;
const prev=S[i-1],same=prev&&!NP.includes(prev.screen)&&!NP.includes(s.screen);
el.querySelector('.head').style.transform=`translateX(${{(1-a)*60}}px)`;
const p=el.querySelector('.phone');if(p){{p.style.transform=same?'':`translateY(${{first?0:(1-a)*70}}px)`;
const r=el.querySelector('.ring'),b=el.querySelector('.tap'),k=(t-s.at-.75)/.55;if(b){{const d=cl(k)*(1-cl(k));b.style.transform=`scale(${{1-.22*d}})`;r.style.opacity=k>0&&k<1?1-k:0;r.style.transform=`scale(${{.5+2.2*out(k)}})`}}else r.style.opacity=0;
el.querySelectorAll('.msg:not(.st)').forEach((m,j)=>{{const q=out((t-s.at-.3-j*.95)/.35);m.style.opacity=q;m.style.transform=`translateY(${{(1-q)*24}}px)`}})}}
el.querySelectorAll('.st').forEach((m,j)=>{{const w=+m.dataset.w,q=(first&&w<=.1)?1:out((t-(w>=0?w-.1:s.at+.15+j*.12))/.4);m.style.opacity=q;m.style.transform=`translateX(${{(1-q)*50}}px)`}});
el.querySelectorAll('.sr').forEach((m,j)=>{{const q=out((t-s.at-.35-j*.14)/.4);m.style.opacity=q;m.style.transform=`scale(${{.3+.7*q}}) rotate(${{(1-q)*-40}}deg)`}});
el.querySelectorAll('.me1 img').forEach(m=>{{m.style.transformOrigin='50% '+m.dataset.oy+'%';m.style.transform=`scale(${{+m.dataset.z*(1+.03*(t-s.at))}})`}});
el.querySelectorAll('.rc').forEach(m=>{{m.style.transform=`translateY(${{(1-a)*90}}px) rotate(${{(1-a)*-3}}deg)`}});
el.querySelectorAll('.cnt').forEach((m,j)=>{{const p=m.closest('.st'),w=p?+p.dataset.w:-1,t0=m.closest('.big')?s.at+.9:first&&w<=.1?.15:(w>=0?w-.1:s.at+.15+j*.12);count(m,t<t0?0:1-Math.pow(1-cl((t-t0)/1.3),3))}});
el.querySelectorAll('.ck').forEach(m=>{{const j=+m.dataset.j,f=+m.dataset.f,q=out((t-s.at-.45-j*.13)/.35);m.style.opacity=q;m.style.clipPath=f<1?`inset(0 0 0 ${{(1-f)*100}}%)`:'';m.style.transform=`translateY(${{(1-q)*-120}}px) scale(${{.5+.5*q}})`}});
el.querySelectorAll('.fl').forEach(m=>{{const q=first&&+m.dataset.d<.5?1:cl((t-s.at-m.dataset.d)/1.5),z=q<.5?4*q*q*q:1-Math.pow(-2*q+2,3)/2;m.style.width=m.dataset.w*z+'%'}});
el.querySelectorAll('.chart').forEach(m=>{{const P=m.querySelector('.ln'),L=P.getTotalLength(),x=cl((t-s.at-.3)/1.7),q=x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,pt=P.getPointAtLength(L*q);P.style.strokeDasharray=L;P.style.strokeDashoffset=L*(1-q);m.querySelector('.ar2').style.opacity=.16*cl((x-.75)*4);const d=m.querySelector('.dt');d.setAttribute('cx',pt.x);d.setAttribute('cy',pt.y);const b=m.querySelector('.bub');b.textContent=fm(+b.dataset.a+(b.dataset.b-b.dataset.a)*q,1);b.style.left=pt.x+'px';b.style.top=pt.y+'px'}});
el.querySelectorAll('.feed').forEach(m=>{{const q=1-Math.pow(1-cl((t-s.at)/Math.max(1.5,s.to-s.at-.3)),2);m.style.transform=`translateY(${{-136*(33)*(1-q)}}px)`}});
el.querySelectorAll('.op').forEach(m=>{{const w=+m.dataset.w,o=w>=0&&t>=w-.1;m.style.background=o?'#c8a45c':'';m.style.color=o?'#14130f':'';m.style.borderColor=o?'#c8a45c':''}});
el.querySelectorAll('.bars i').forEach(m=>m.style.height=out((t-s.at-.2)/.8)*m.dataset.h*.62+'%');
el.querySelectorAll('li:not(.st)').forEach((m,j)=>{{const q=out((t-s.at-.15-j*.12)/.4);m.style.opacity=q;m.style.transform=`translateX(${{(1-q)*60}}px)`}})}});
const last=S[S.length-1],c=C.filter(c=>c.a-.05<=t).pop();cap.textContent=c?c.t:'';}};
window.check=()=>{{const bad=[];document.querySelectorAll('.head').forEach(h=>{{const r=h.querySelector('h1').getBoundingClientRect();if(r.height>250)bad.push(h.innerText)}});document.querySelectorAll('.rows,.num,.vs,ol').forEach(h=>{{if(h.scrollWidth>h.clientWidth+1||h.getBoundingClientRect().bottom>1430)bad.push(h.innerText)}});C.forEach(c=>{{cap.textContent=c.t;if(cap.scrollHeight>165||cap.scrollWidth>890)bad.push(c.t)}});return bad}};</script></html>'''
tmp=tempfile.mkdtemp(); f=os.path.join(tmp,'v.html'); open(f,'w').write(page)
with sync_playwright() as p:
    x=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')
    b=p.chromium.launch(**({'executable_path':x[0]} if x else {})); g=b.new_page(viewport={'width':1080,'height':1920}); g.on('pageerror',lambda er:sys.exit(str(er)))
    g.goto('file://'+f); g.evaluate('document.fonts.ready'); g.wait_for_timeout(500)
    bad=g.evaluate('check()'); assert not bad, f'نص طويل: {bad}'
    if shots:
        os.makedirs(shots,exist_ok=True)
        for i,s in enumerate(spec):
            g.evaluate(f"seek({min(s['to']-.25,END-.1)})"); g.screenshot(path=f'{shots}/{i}.png')
        sys.exit()
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-i',audio,'-map','0:v','-map','1:a','-af',f'loudnorm=I=-14:TP=-1.5:LRA=11,apad=pad_dur=2','-t',str(END),'-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(int(END*FPS)):
        g.evaluate(f'seek({i/FPS})'); ff.stdin.write(g.screenshot(type='jpeg',quality=95))
    ff.stdin.close(); assert ff.wait()==0
print(out,round(END,1))
