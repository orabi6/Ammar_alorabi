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
  var title={ar:document.title,en:'Ammar Alorabi | Ads and online stores'};

  // composer: each select is as wide as its words, so the line reads as a sentence
  var probe=document.createElement('span'); probe.style.cssText='position:absolute;top:0;visibility:hidden;white-space:nowrap'; document.querySelector('.say').appendChild(probe);
  function fit(){Object.keys(OPT).forEach(function(k){probe.textContent=$(k).value;$(k).style.width=Math.ceil(probe.getBoundingClientRect().width+34)+'px'})}
  function link(){
    var v=function(k){return $(k).value}, u='https://wa.me/'+PHONE+'?text=';
    $('send').href=u+encodeURIComponent(lang==='ar'?'السلام عليكم عمار، عندي '+v('biz')+' في '+v('city')+' وأبي '+v('need')+'.':'Hi Ammar, I have '+v('biz')+' in '+v('city')+' and I need '+v('need')+'.');
    $('float').href=u+encodeURIComponent(lang==='ar'?'السلام عليكم عمار، شفت موقعك وأبي أستفسر.':'Hi Ammar, I saw your website and have a question.');
  }
  function fill(){Object.keys(OPT).forEach(function(k){var s=$(k),i=Math.max(s.selectedIndex,0);s.innerHTML='';OPT[k].forEach(function(o){s.add(new Option(o[lang==='ar'?0:1]))});s.selectedIndex=i});fit();link()}

  // break-even from the visitor's own numbers
  function calc(){
    var a=+$('aov').value,m=+$('mg').value,o=$('out');
    if(!(a>0)||!(m>0&&m<=100)){o.textContent=lang==='ar'?'اكتب متوسط الطلب، ونسبة ربح من 1 إلى 100.':'Enter an average order and a profit from 1 to 100%.';return}
    var c=(a*m/100).toFixed(1).replace('.0',''),r=(100/m).toFixed(1).replace('.0','');
    o.innerHTML=lang==='ar'?'أقصى تكلفة للطلب بدون خسارة <b>'+c+' ريال</b><br>يعني كل ريال إعلان لازم يرجع <b>'+r+' ريال</b> مبيعات على الأقل.':'The most an order can cost you is <b>SAR '+c+'</b><br>So each riyal of ads must bring back at least <b>SAR '+r+'</b> in sales.';
  }
  function paused(){return root.classList.contains('still')}
  function plabel(){$('pause').textContent=paused()?(lang==='ar'?'تشغيل الحركة':'Play motion'):(lang==='ar'?'إيقاف الحركة':'Pause motion')}
  function set(l){
    lang=l;root.lang=l;root.dir=l==='ar'?'rtl':'ltr';document.title=title[l];
    nodes.forEach(function(n){n.textContent=n.dataset[l]});
    $('lang').textContent=l==='ar'?'English':'العربية';$('lang').lang=l==='ar'?'en':'ar';
    try{localStorage.setItem('siteLang',l)}catch(e){}
    fill();calc();plabel();
  }
  Object.keys(OPT).forEach(function(k){$(k).addEventListener('change',function(){fit();link()})});
  ['aov','mg'].forEach(function(k){$(k).addEventListener('input',calc)});
  $('lang').addEventListener('click',function(){set(lang==='ar'?'en':'ar')});
  $('pause').addEventListener('click',function(){root.classList.toggle('still');this.setAttribute('aria-pressed',paused());plabel()});
  addEventListener('resize',fit); if(document.fonts&&document.fonts.ready)document.fonts.ready.then(fit);

  // reviews over the photo
  var t=[].slice.call($('tick').children),i=0;
  if(!calm)setInterval(function(){if(paused()||document.hidden)return;t[i].hidden=true;i=(i+1)%t.length;t[i].hidden=false},4500);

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
  document.querySelector('.shots').addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;box.querySelector('img').src=b.dataset.full;box.showModal()});
  box.addEventListener('click',function(e){if(e.target===box||e.target.tagName==='BUTTON')box.close()});

  var saved;try{saved=localStorage.getItem('siteLang')}catch(e){}
  set(saved==='en'?'en':'ar');
})();
