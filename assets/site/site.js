(function(){
  var PHONE='966502209062', lang='ar', $=function(i){return document.getElementById(i)}, root=document.documentElement;
  var calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
  root.classList.add('js');
  var OPT={
    biz:[['متجر إلكتروني','an online store'],['مطعم أو كافيه','a restaurant or café'],['عيادة أو مركز تجميل','a clinic or beauty center'],['شركة مقاولات أو عقار','a contracting or real estate company'],['مشروع ثاني','another business']],
    city:[['الرياض','Riyadh'],['جدة','Jeddah'],['مدينة ثانية بالسعودية','another Saudi city'],['قطر','Qatar'],['الخليج','the Gulf']],
    need:[['حملة إعلانية','an ad campaign'],['فحص حملاتي الحالية','a check of my current ads'],['تجهيز أو تحسين متجر','a store set up or improved'],['لوحة تقارير','a reports dashboard'],['الظهور في قوقل','to show up on Google']]
  };
  var nodes=[].slice.call(document.querySelectorAll('[data-en]')); nodes.forEach(function(n){n.dataset.ar=n.textContent});
  var title={ar:document.title,en:root.dataset.titleEn||document.title}, arOnly=root.hasAttribute('data-ar-only'), home=!!$('send');

  // composer: each select is as wide as its words, so the line reads as a sentence
  var probe=document.createElement('span'); if(home) probe.style.cssText='position:absolute;top:0;visibility:hidden;white-space:nowrap'; if(home)document.querySelector('.say').appendChild(probe);
  function fit(){Object.keys(OPT).forEach(function(k){probe.textContent=$(k).value;$(k).style.width=Math.ceil(probe.getBoundingClientRect().width+34)+'px'})}
  function link(){
    var v=function(k){return $(k).value}, u='https://wa.me/'+PHONE+'?text=';
    if(home)$('send').href=u+encodeURIComponent(lang==='ar'?'السلام عليكم عمار، عندي '+v('biz')+' في '+v('city')+' وأبي '+v('need')+'.':'Hi Ammar, I have '+v('biz')+' in '+v('city')+' and I need '+v('need')+'.');
    $('float').href=u+encodeURIComponent(lang==='ar'?'السلام عليكم عمار، شفت موقعك وأبي أستفسر.':'Hi Ammar, I saw your website and have a question.');
  }
  function fill(){if(!home)return link();Object.keys(OPT).forEach(function(k){var s=$(k),i=Math.max(s.selectedIndex,0);s.innerHTML='';OPT[k].forEach(function(o){s.add(new Option(o[lang==='ar'?0:1]))});s.selectedIndex=i});fit();link()}

  // break-even from the visitor's own numbers
  function calc(){
    if(!$('aov'))return;
    var a=+$('aov').value,m=+$('mg').value,o=$('out');
    if(!(a>0)||!(m>0&&m<=100)){o.textContent=lang==='ar'?'اكتب متوسط الطلب، ونسبة ربح من 1 إلى 100.':'Enter an average order and a profit from 1 to 100%.';return}
    var c=(a*m/100).toFixed(1).replace('.0',''),r=(100/m).toFixed(1).replace('.0','');
    o.innerHTML=lang==='ar'?'أقصى تكلفة للطلب بدون خسارة <b>'+c+' ريال</b><br>يعني كل ريال إعلان لازم يرجع <b>'+r+' ريال</b> مبيعات على الأقل.':'The most an order can cost you is <b>SAR '+c+'</b><br>So each riyal of ads must bring back at least <b>SAR '+r+'</b> in sales.';
  }
  function paused(){return root.classList.contains('still')}
  function plabel(){if($('pause'))$('pause').textContent=paused()?(lang==='ar'?'تشغيل الحركة':'Play motion'):(lang==='ar'?'إيقاف الحركة':'Pause motion')}
  function set(l){
    lang=l;root.lang=l;root.dir=l==='ar'?'rtl':'ltr';document.title=title[l];
    nodes.forEach(function(n){n.textContent=n.dataset[l]});
    if($('lang')){$('lang').textContent=l==='ar'?'English':'العربية';$('lang').lang=l==='ar'?'en':'ar'}
    if(!arOnly)try{localStorage.setItem('siteLang',l)}catch(e){}
    fill();calc();plabel();
  }
  if(home)Object.keys(OPT).forEach(function(k){$(k).addEventListener('change',function(){fit();link()})});
  if($('aov'))['aov','mg'].forEach(function(k){$(k).addEventListener('input',calc)});
  if($('lang'))$('lang').addEventListener('click',function(){set(lang==='ar'?'en':'ar')});
  if($('pause'))$('pause').addEventListener('click',function(){root.classList.toggle('still');this.setAttribute('aria-pressed',paused());plabel()});
  $('menu').addEventListener('click',function(){var o=$('nav').classList.toggle('open');this.setAttribute('aria-expanded',o)});
  $('nav').addEventListener('click',function(){this.classList.remove('open');$('menu').setAttribute('aria-expanded',false)});
  if(home)addEventListener('resize',fit); if(home&&document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);

  // reviews over the photo: change by themselves, or with a swipe
  if($('tick')){
    var tk=$('tick'),t=[].slice.call(tk.children),i=0,wait=0,x0=null;
    var go=function(d){t[i].hidden=true;i=(i+d+t.length)%t.length;t[i].hidden=false};
    if(!calm)setInterval(function(){if(paused()||document.hidden||Date.now()<wait)return;go(1)},4500);
    tk.addEventListener('pointerdown',function(e){x0=e.clientX;wait=Date.now()+9000});
    addEventListener('pointerup',function(e){if(x0===null)return;var d=e.clientX-x0;x0=null;if(Math.abs(d)>30)go(d>0?1:-1)});
    addEventListener('pointercancel',function(){x0=null});
  }

  // moving rows: they drift on their own, and a finger, mouse, wheel or arrow key takes over
  [].forEach.call(document.querySelectorAll('.belt'),function(b){
    var v=+b.dataset.v||30,pos=0,hold=0,touch=false,over=false,seen=false,last=0,mx=null,moved=0,ul=b.firstElementChild;
    var half=function(){return ul.scrollWidth/2};
    var wrap=function(p){var h=half();return h?((p%h)+h)%h:0};
    var rest=function(ms){hold=Math.max(hold,Date.now()+ms)};
    b.scrollLeft=pos=v<0?half()-1:1;
    function tick(ts){
      var dt=Math.min(ts-last,60)/1000;last=ts;
      if(!calm&&seen&&!paused()&&!touch&&!over&&mx===null&&Date.now()>hold&&!b.contains(document.activeElement&&document.activeElement.matches(':focus-visible')?document.activeElement:null)){
        if(Math.abs(b.scrollLeft-pos)>2)pos=b.scrollLeft;
        pos=wrap(pos+v*dt);b.scrollLeft=pos;
      }
      if(seen)requestAnimationFrame(tick);
    }
    // endless in both directions, also while the finger is moving it
    b.addEventListener('scroll',function(){var h=half(),x=b.scrollLeft;if(x<=0)b.scrollLeft=x+h;else if(x>=h+1&&x>=b.scrollWidth-b.clientWidth-1)b.scrollLeft=x-h;if(touch||mx!==null)rest(2500)},{passive:true});
    b.addEventListener('touchstart',function(){touch=true;var x=b.scrollLeft;if(x<half()*.25)b.scrollLeft=x+half()},{passive:true});
    ['touchend','touchcancel'].forEach(function(n){b.addEventListener(n,function(){touch=false;rest(3000)},{passive:true})});
    b.addEventListener('wheel',function(){rest(2500)},{passive:true});
    b.addEventListener('pointerenter',function(e){if(e.pointerType==='mouse')over=true});
    b.addEventListener('pointerleave',function(e){if(e.pointerType==='mouse')over=false});
    b.addEventListener('pointerdown',function(e){if(e.pointerType!=='mouse'||e.button)return;mx=e.clientX;moved=0;e.preventDefault()});
    addEventListener('pointermove',function(e){if(mx===null)return;var d=e.clientX-mx;mx=e.clientX;moved+=Math.abs(d);if(moved>5)b.classList.add('drag');b.scrollLeft=wrap(b.scrollLeft-d)||1});
    addEventListener('pointerup',function(){if(mx===null)return;mx=null;rest(1500);setTimeout(function(){b.classList.remove('drag')},0)});
    b.addEventListener('click',function(e){if(moved>5){e.stopPropagation();e.preventDefault();moved=0}},true);
    if('IntersectionObserver' in window)new IntersectionObserver(function(es){var s=es[0].isIntersecting;if(s&&!seen){seen=true;last=performance.now();requestAnimationFrame(tick)}else seen=s}).observe(b);
  });

  // numbers count up once, when they come into view
  function count(el){
    var n=+el.dataset.n,d=(el.dataset.n.split('.')[1]||'').length,s=el.dataset.s,b=null;
    function f(x){el.textContent=(d?x.toFixed(d):Math.round(x).toLocaleString('en'))+s}
    function step(ts){b=b||ts;var p=Math.min((ts-b)/1400,1);f(n*(1-Math.pow(1-p,3)));if(p<1)requestAnimationFrame(step)}
    requestAnimationFrame(step);
  }
  var seen=[].slice.call(document.querySelectorAll('[data-n],.race'));
  if(calm||!('IntersectionObserver' in window))seen.forEach(function(e){e.classList.add('on')});
  else{var io=new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;io.unobserve(e.target);e.target.classList.add('on');if(e.target.dataset.n)count(e.target)})},{threshold:.4});seen.forEach(function(e){io.observe(e)})}

  var box=$('box');
  if(box){
  document.querySelector('.shots').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;box.querySelector('img').src=b.dataset.full;box.showModal()});
  box.addEventListener('click',function(e){if(e.target===box||e.target.tagName==='BUTTON')box.close()});
  }

  var saved;try{saved=localStorage.getItem('siteLang')}catch(e){}
  set(saved==='en'&&!arOnly?'en':'ar');
})();
