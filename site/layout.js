/* هدر، فوتر و فهرست محصولات مشترک همه صفحه‌ها.
   در <body data-page="..."> بلافاصله بعد از تگ body صدا زده می‌شود تا هدر بدون پرش صفحه ساخته شود. */
(function(){
/* زبان از آدرس: صفحه‌های ریشه انگلیسی‌اند (ساخته‌شده با `node site/build-en.mjs`)، fa/ فارسی (منبع).
   صفحهٔ fa/ خودش <html lang="fa" dir="rtl" data-root="../"> دارد؛ R پیشوند فایل‌های سایت از آن صفحه است.
   متن انگلیسی صفحه‌ها در data-en (محتوا) و data-en-<ویژگی> (مثلاً data-en-alt)؛ موتور هم از <html lang> می‌خواند. */
var H=document.documentElement, EN=window.EN=H.lang==='en', R=H.getAttribute('data-root')||'';
var file=location.pathname.split('/').pop(), qs=new URLSearchParams(location.search);
var ql=qs.get('lang'); if(ql==='en'&&!EN||ql==='fa'&&EN){ qs.delete('lang'); location.replace((EN?'fa/':'../')+file+(String(qs)?'?'+qs:'')+location.hash); }   // لینک‌های قدیمی ?lang=
var L=window.L=function(fa,en){ return EN?en:fa; };
if(EN){ document.write('<script src="'+R+'site/en.js"><\/script>'); H.classList.add('en-wait'); setTimeout(function(){ H.classList.remove('en-wait'); },1500); }
var CATALOG=window.CATALOG=[
  { id:'chaise', cat:'sofa', url:'chaise.html', img:'site/img/chaise.webp', code:'bench-R160', name:'نیمکت رکوکو کنده‌کاری',
    desc:'پشتی مشبک تمام کنده‌کاری با مدالیون بیضی، پایه‌های کابریول و تشک چرم. رنگ چوب و تشک دلخواه.',
    tags:['کنده‌کاری مشبک','چرم یا مخمل','۵ رنگ چوب','۵ رنگ تشک'], dots:['#1a1915','#a42b22','#3a2417','#c9a45c'],
    en:{ name:'Carved Rococo Bench', desc:'A fully carved openwork back with an oval medallion, cabriole legs and a leather seat. Choose any wood and seat color.',
      tags:['Openwork carving','Leather or velvet','5 wood colors','5 seat colors'] } },
  { id:'chester', cat:'sofa', url:'chester.html', img:'site/img/chester.webp', code:'sofa-C224', name:'کاناپه چستر رویال',
    desc:'دسته‌های لوله‌ای کاپیتونی، چرم براق و کلاف کنده‌کاری با پایه کابریول. رنگ چرم، کلاف و کوسن دلخواه.',
    tags:['دوخت کانالی','کلاف کنده‌کاری','کوسن جابه‌جاشونده','۴ جنس رویه'], dots:['#17202b','#141414','#2d2b37','#4a2418'],
    en:{ name:'Royal Chesterfield Sofa', desc:'Tufted rolled arms, rich upholstery and a carved frame on cabriole legs. Choose the upholstery, frame and pillow colors.',
      tags:['Channel tufting','Carved frame','Movable pillows','4 upholstery types'] } },
  { id:'modern', cat:'sofa', url:'modern.html', img:'site/img/modern.webp', code:'sofa-M220', name:'مبل مدرن راحتی',
    desc:'کاناپه سه‌نفره با پشتی کانالی، دسته‌های طوماری و کلاف منبت‌کاری. رنگ کلاف، رنگ و جنس پارچه و چیدمان کوسن‌ها دلخواه.',
    tags:['پشتی کانالی','کلاف منبت','کوسن روی ریل','۶ جنس پارچه'], dots:['#cbc4b7','#141414','#dccdb4','#e0c5ae'],
    en:{ name:'Modern Comfort Sofa', desc:'A three-seater with a channel-tufted back, scroll arms and a carved frame. Choose the frame color, the fabric and the pillow layout.',
      tags:['Channel back','Carved frame','Pillows on a rail','6 fabrics'] } },
  { id:'console', cat:'table', url:'console.html', img:'site/img/console.webp', code:'console-V138', name:'کنسول کلاسیک کنده‌کاری',
    desc:'رویه موج‌دار، دامنه منبت و پایه‌های کابریول با برگ کنگری کنده‌کاری‌شده. رنگ و براقی دلخواه.',
    tags:['کنده‌کاری برجسته','۶ رنگ','مات یا براق'], dots:['#9aad8e','#efe9df','#0c0c0d','#c9a45c'],
    en:{ name:'Classic Carved Console', desc:'A wavy top, carved apron and cabriole legs with carved acanthus leaves. Choose any color and finish.',
      tags:['Deep carving','6 colors','Matte or gloss'] } }
];
CATALOG.forEach(function(p){ p.img=R+p.img; if(EN) for(var k in p.en) p[k]=p.en[k]; });
var CATS=window.CATS=EN?{ sofa:'Sofas', table:'Consoles & tables' }:{ sofa:'مبل', table:'کنسول و میز' };

var page=document.body.getAttribute('data-page')||'';
var logo='<span class="logo-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 11V8a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3"/><path d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v4a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1z"/><path d="M5 18v2M19 18v2"/></svg></span>';
var ext='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/></svg>';
var nav=[['home','./',L('خانه','Home')],['products','products.html',L('محصولات','Products')],['ar','ar.html',L('نمایش در خانه (AR)','View at home (AR)')],['contact','contact.html',L('سفارش و تماس','Order & contact')]];
var brand=L('دکورا','Dekora'), demo=L('نسخه نمایشی','Demo version');
var other=EN?'fa/':'../';   // زبان دیگر: انگلیسی ریشه ↔ فارسی fa/
var langBtn='<a class="lang-btn" href="'+other+file+location.search+'" hreflang="'+(EN?'fa':'en')+'" lang="'+(EN?'fa':'en')+'" aria-label="'+(EN?'نسخه فارسی':'English version')+'">'+(EN?'فا':'EN')+'</a>';
var navHtml=nav.map(function(n){ return '<a href="'+n[1]+'"'+(n[0]===page?' class="on" aria-current="page"':'')+'>'+n[2]+'</a>'; }).join('');

document.write('<header class="hdr" id="hdr"><div class="wrap">'+
  '<a class="logo" href="./" aria-label="'+brand+'">'+logo+'<span><b>'+brand+'</b><small>'+demo+'</small></span></a>'+
  '<nav class="nav" id="nav">'+navHtml+'</nav>'+
  langBtn+'<a class="btn btn-light btn-sm hdr-cta" href="products.html">'+L('همه محصولات','All products')+'</a>'+
  '<button class="menu-btn" id="menuBtn" aria-label="'+L('منو','Menu')+'" aria-expanded="false"><span></span></button>'+
  '</div></header>');

window.siteFooter=function(){
  var prods=CATALOG.map(function(p){ return '<li><a href="'+p.url+'">'+p.name+'</a></li>'; }).join('');
  document.write('<footer class="ftr"><div class="wrap">'+
    '<div><a class="logo" href="./">'+logo+'<span><b style="color:var(--ink)">'+brand+'</b><small>'+demo+'</small></span></a>'+
    '<p style="margin:14px 0 0;max-width:340px">'+L('نمایش سه‌بعدی و واقعیت افزوده مبلمان؛ قبل از خرید، در خانه خودتان ببینید.','3D and augmented reality for furniture: see it in your own home before you buy.')+'</p></div>'+
    '<div><h4>'+L('محصولات','Products')+'</h4><ul>'+prods+'</ul></div>'+
    '<div><h4>'+L('راهنما','Help')+'</h4><ul><li><a href="products.html">'+L('همه محصولات','All products')+'</a></li><li><a href="ar.html">'+L('راهنمای نمایش در خانه','View-at-home guide')+'</a></li><li><a href="contact.html">'+L('سفارش و تماس','Order & contact')+'</a></li></ul></div>'+
    '<div class="copy"><span>'+L('© ۱۴۰۵ دکورا','© 2026 Dekora')+'</span><span>'+demo+'</span></div>'+
    '</div></footer>');
};

/* کارت محصول (صفحه اصلی و صفحه محصولات) */
var arrow='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5M11 6l-6 6 6 6"/></svg>';
var cube='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><path d="M12 2l9 5v10l-9 5-9-5V7z"/><path d="M12 22V12M21 7l-9 5-9-5"/></svg>';
window.productCard=function(p){
  return '<a class="p-card reveal" href="'+p.url+'" data-cat="'+p.cat+'">'+
    '<div class="p-img"><span class="badge3d">'+cube+L('سه‌بعدی + AR','3D + AR')+'</span><img src="'+p.img+'" alt="'+p.name+'" loading="lazy" width="1400" height="900"></div>'+
    '<div class="p-body"><span class="code">'+p.code+'</span><h3>'+p.name+'</h3><p>'+p.desc+'</p>'+
    '<div class="tags">'+p.tags.map(function(t){ return '<span>'+t+'</span>'; }).join('')+'</div>'+
    '<div class="p-foot"><div class="dots" aria-hidden="true">'+p.dots.map(function(c){ return '<span style="background:'+c+'"></span>'; }).join('')+'</div>'+
    '<span class="go">'+L('طراحی کنید','Design yours')+'<i>'+arrow+'</i></span></div></div></a>';
};

/* متن انگلیسی صفحه: data-en-<ویژگی> ← همان ویژگی؛ data-en ← محتوا (اگر آیکن دارد، فقط متنش عوض می‌شود) */
function swap(){
  document.querySelectorAll('*').forEach(function(el){ for(var i=0;i<el.attributes.length;i++){ var a=el.attributes[i];
    if(a.name.indexOf('data-en-')===0) el.setAttribute(a.name.slice(8),a.value); } });
  document.querySelectorAll('[data-en]').forEach(function(el){ var v=el.getAttribute('data-en');
    if(el.tagName!=='TITLE'&&el.querySelector('svg,i:empty')){ var t=[].filter.call(el.childNodes,function(n){ return n.nodeType===3&&n.nodeValue.trim(); });
      if(t.length){ t[0].nodeValue=v; t.slice(1).forEach(function(n){ n.remove(); }); } }
    else el.innerHTML=v; });
}
document.addEventListener('DOMContentLoaded',function(){
  if(EN){ try{ swap(); }finally{ H.classList.remove('en-wait'); } }
  var h=document.getElementById('hdr'), b=document.getElementById('menuBtn');
  h.querySelector('.lang-btn').addEventListener('click',function(){ this.href=other+file+location.search; });   // طرح فعلی (رنگ‌ها) با زبان دیگر هم باز شود
  b.addEventListener('click',function(){ var o=h.classList.toggle('open'); b.setAttribute('aria-expanded',o); });
  document.getElementById('nav').addEventListener('click',function(e){ if(e.target.closest('a')){ h.classList.remove('open'); b.setAttribute('aria-expanded',false); } });
  var on=function(){ h.classList.toggle('scrolled',scrollY>8); }; on(); addEventListener('scroll',on,{passive:true});
  var els=document.querySelectorAll('.reveal');
  if('IntersectionObserver' in window){
    var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } }); },{rootMargin:'0px 0px -6% 0px'});
    els.forEach(function(el){ io.observe(el); });
  } else els.forEach(function(el){ el.classList.add('in'); });
});
})();
