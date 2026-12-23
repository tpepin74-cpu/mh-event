/* MH Event — V2 · interactions */
(function(){
  "use strict";
  var d=document, html=d.documentElement, body=d.body;
  var RM=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function $(s,c){return (c||d).querySelector(s)}
  function $$(s,c){return Array.prototype.slice.call((c||d).querySelectorAll(s))}

  /* ---------- Préchargeur : logo seul, retiré dès que la page est prête ---------- */
  var loader=$(".loader");
  if(loader){
    var first=html.classList.contains("ld-first"), t0=window.__mhT0||Date.now();
    var hide=function(){ if(loader.classList.contains("out")) return; var wait=Math.max(0,(first?1100:250)-(Date.now()-t0));
      setTimeout(function(){ loader.classList.add("out"); body.classList.add("ready"); setTimeout(function(){ if(loader.parentNode) loader.parentNode.removeChild(loader) },900) },wait) };
    if(d.readyState==="complete") hide(); else window.addEventListener("load",hide);
    setTimeout(hide,first?3200:1500);
  }

  /* ---------- En-tête : plein au défilement, masqué en descendant ---------- */
  var hdr=$(".hdr"), tab=$(".tabbar"), lastY=0, ticking=false, light=hdr&&hdr.classList.contains("light");
  function onScroll(){
    var y=window.scrollY;
    if(hdr){ if(!light) hdr.classList.toggle("solid",y>40);
      if(y>480&&y>lastY+4&&!body.classList.contains("menu-open")) hdr.classList.add("hide"); else if(y<lastY-4||y<480) hdr.classList.remove("hide"); }
    if(tab){ var nearEnd=(window.innerHeight+y)>=(d.documentElement.scrollHeight-40); tab.classList.toggle("hide",nearEnd) }
    var prog=$(".ev-progress"); if(prog){ var h=d.documentElement.scrollHeight-window.innerHeight; prog.style.transform="scaleX("+(h>0?y/h:0)+")" }
    lastY=y; ticking=false;
  }
  window.addEventListener("scroll",function(){ if(!ticking){ requestAnimationFrame(onScroll); ticking=true } },{passive:true});
  onScroll();

  /* ---------- Menu plein écran ---------- */
  var menu=$("#menu"), mv=menu?$("video",menu):null, lastFocus=null;
  function openMenu(){ if(!menu) return; lastFocus=d.activeElement; menu.classList.add("on"); menu.setAttribute("aria-hidden","false"); body.classList.add("menu-open");
    $$(".m-nav>li",menu).forEach(function(li,i){ li.style.transitionDelay=(RM?0:.35+i*.05)+"s" });
    if(mv&&!RM){ if(!mv.dataset.ok){ mv.dataset.ok=1; if(mv.dataset.poster) mv.poster=mv.dataset.poster; $$("source[data-src]",mv).forEach(function(s){ s.src=s.getAttribute("data-src") }); mv.load() } var p=mv.play(); if(p&&p.catch) p.catch(function(){}) }
    setTimeout(function(){ var c=$(".m-close",menu); if(c) c.focus({preventScroll:true}) },80) }
  function closeMenu(){ if(!menu||!menu.classList.contains("on")) return; menu.classList.remove("on"); menu.setAttribute("aria-hidden","true"); body.classList.remove("menu-open");
    $$(".m-nav>li",menu).forEach(function(li){ li.style.transitionDelay="0s" }); if(mv) setTimeout(function(){ mv.pause() },900); if(lastFocus) lastFocus.focus({preventScroll:true}) }
  $$("[data-menu]").forEach(function(b){ b.addEventListener("click",function(e){ e.preventDefault(); openMenu() }) });
  $$("[data-menu-close]").forEach(function(b){ b.addEventListener("click",closeMenu) });
  d.addEventListener("keydown",function(e){ if(e.key==="Escape") closeMenu() });
  if(menu) menu.addEventListener("keydown",function(e){ if(e.key!=="Tab") return; var f=$$("a,button",menu).filter(function(x){return x.offsetParent!==null}); if(!f.length) return;
    if(e.shiftKey&&d.activeElement===f[0]){ e.preventDefault(); f[f.length-1].focus() } else if(!e.shiftKey&&d.activeElement===f[f.length-1]){ e.preventDefault(); f[0].focus() } });

  /* ---------- Vidéo d'accueil : pause accessible, coupée si animations réduites ---------- */
  var hv=$(".hero video"), hp=$(".v-pause");
  if(hv){
    var save=navigator.connection&&navigator.connection.saveData;
    var setP=function(p){ if(p) hv.pause(); else { var r=hv.play(); if(r&&r.catch) r.catch(function(){}) } if(hp){ hp.setAttribute("aria-pressed",p?"true":"false"); hp.setAttribute("aria-label",p?"Lire la vidéo":"Mettre la vidéo en pause"); hp.innerHTML=p?'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg>':'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z" fill="currentColor"/></svg>' } };
    if(RM||save){ hv.removeAttribute("autoplay"); setP(true) }
    if(hp) hp.addEventListener("click",function(){ setP(!hv.paused) });
  }
  var hero=$(".hero,.ev-hero");
  if(hero&&"IntersectionObserver" in window){ new IntersectionObserver(function(es){ body.classList.toggle("hero-in",es[0].intersectionRatio>.4) },{threshold:[0,.4,.7,1]}).observe(hero) }

  /* ---------- Apparition douce des textes ---------- */
  var fades=$$(".fade");
  if("IntersectionObserver" in window&&!RM){ var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add("in"); io.unobserve(e.target) } }) },{rootMargin:"0px 0px -8% 0px"}); fades.forEach(function(f){ io.observe(f) }) }
  else fades.forEach(function(f){ f.classList.add("in") });

  /* ---------- Réalisations : filtres ---------- */
  var fl=$(".filters");
  if(fl){
    var items=$$(".vg"), live=$("#vign-live"), empty=$(".vign-empty");
    var state={cat:"all",time:"all"};
    var apply=function(){ var n=0; items.forEach(function(it){ var ok=(state.cat==="all"||it.dataset.cat===state.cat)&&(state.time==="all"||it.dataset.time===state.time); it.hidden=!ok; if(ok) n++ });
      if(live) live.textContent=n+" événement"+(n>1?"s":""); if(empty) empty.hidden=n>0 };
    $$("button",fl).forEach(function(b){ b.addEventListener("click",function(){ var g=b.dataset.g;
      if(b.getAttribute("aria-pressed")==="true"&&b.dataset.v!=="all"){ state[g]="all"; b.setAttribute("aria-pressed","false"); var a=$('button[data-g="'+g+'"][data-v="all"]',fl); if(a) a.setAttribute("aria-pressed","true") }
      else { $$('button[data-g="'+g+'"]',fl).forEach(function(x){ x.setAttribute("aria-pressed","false") }); b.setAttribute("aria-pressed","true"); state[g]=b.dataset.v }
      apply() }) });
    var q=location.hash.replace("#","");
    if(q){ var pre=$('button[data-v="'+q+'"]',fl); if(pre) pre.click() }
  }

  /* ---------- Page événement : chapitres ---------- */
  var idx=$$(".ev-index a");
  if(idx.length&&"IntersectionObserver" in window){
    var secs=idx.map(function(a){ return d.getElementById(a.getAttribute("href").slice(1)) });
    var io2=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ var i=secs.indexOf(e.target); idx.forEach(function(a,j){ a.classList.toggle("on",j===i) }) } }) },{rootMargin:"-45% 0px -50% 0px"});
    secs.forEach(function(s){ if(s) io2.observe(s) });
  }

  /* ---------- Formulaires : message prêt à envoyer ---------- */
  function mailForm(form,subjectFn,labels){
    form.addEventListener("submit",function(e){
      e.preventDefault();
      var bad=null; $$("[required]",form).forEach(function(i){ var ok=i.type==="checkbox"?i.checked:(i.type==="radio"?!!form.querySelector('input[name="'+i.name+'"]:checked'):!!i.value.trim()); if(i.type==="email"&&ok) ok=/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(i.value.trim()); i.setAttribute("aria-invalid",ok?"false":"true"); if(!ok&&!bad) bad=i });
      if(bad){ bad.focus(); return }
      var fd=new FormData(form), acc={}, lines=[];
      fd.forEach(function(v,k){ if(k==="consent"||!String(v).trim()) return; acc[k]=acc[k]?acc[k]+", "+v:v });
      Object.keys(acc).forEach(function(k){ lines.push((labels[k]||k)+" : "+acc[k]) });
      var text=lines.join("\n"), done=form.parentNode.querySelector(".done");
      form.hidden=true; done.hidden=false;
      var rc=$(".recap",done); if(rc) rc.textContent=text;
      $("[data-mailto]",done).href="mailto:contact@mh-event.fr?subject="+encodeURIComponent(subjectFn(acc))+"&body="+encodeURIComponent(text);
      var cp=$("[data-copy]",done); if(cp) cp.addEventListener("click",function(){ try{ navigator.clipboard.writeText(text).then(function(){ cp.textContent="Copié" }) }catch(err){} });
      done.scrollIntoView({behavior:RM?"auto":"smooth",block:"center"});
    });
  }
  var dv=$("#devis-form");
  if(dv) mailForm(dv,function(a){ return "Demande de devis — "+(a.type||"événement")+(a.date?" — "+a.date:"") },{type:"Type d'événement",date:"Date souhaitée",lieu:"Lieu / ville",invites:"Nombre d'invités",budget:"Budget estimatif",prestations:"Prestations",details:"Projet",prenom:"Prénom",nom:"Nom",societe:"Société",tel:"Téléphone",email:"E-mail"});
  var cf=$("#contact-form");
  if(cf) mailForm(cf,function(a){ return "Message — "+(a.sujet||"site") },{nom:"Nom",email:"E-mail",tel:"Téléphone",sujet:"Sujet",message:"Message"});
  var pre=$("#devis-form [name=type]") ? new URLSearchParams(location.search).get("type") : null;
  if(pre){ $$("#devis-form input[name=type]").forEach(function(r){ if(r.value===pre) r.checked=true }) }

  $$("[data-year]").forEach(function(e){ e.textContent=new Date().getFullYear() });
})();

/* ---------- Accueil : animations d'entrée au défilement (titres mot à mot, images en rideau, chiffres) ---------- */
(function(){
  var body=document.body; if(!body.classList.contains("home")) return;
  if(window.matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver" in window)) return;
  var html=document.documentElement; html.classList.add("anim");
  function split(el,unit){
    var n=0, walk=function(node){
      [].slice.call(node.childNodes).forEach(function(c){
        if(c.nodeType===3){
          var parts=c.textContent.split(/([ \t\n\r]+)/), frag=document.createDocumentFragment();
          parts.forEach(function(p){
            if(!p) return;
            if(/^\s+$/.test(p)){ frag.appendChild(document.createTextNode(" ")); return }
            var w=document.createElement("span"); w.className="sw";
            if(unit==="char"){ p.split("").forEach(function(ch){ var i=document.createElement("span"); i.className="si"; i.style.setProperty("--i",n++); i.textContent=ch; w.appendChild(i) }) }
            else { var i=document.createElement("span"); i.className="si"; i.style.setProperty("--i",n++); i.textContent=p; w.appendChild(i) }
            frag.appendChild(w);
          });
          c.parentNode.replaceChild(frag,c);
        } else if(c.nodeType===1 && !c.classList.contains("sr")) walk(c);
      });
    };
    walk(el); el.classList.add("split"); el.classList.remove("fade"); return el;
  }
  var io=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ var t=e.target; (t._cur||t).classList.add("on"); io.unobserve(t) } }) },{rootMargin:"0px 0px -12% 0px",threshold:.05});
  var q=function(s){ return [].slice.call(document.querySelectorAll(s)) };

  /* Hero : lettres une à une, villes en cascade */
  q(".hh-t").forEach(function(t){ split(t,"char"); setTimeout(function(){ t.classList.add("on") },html.classList.contains("ld-first")?1300:350) });
  q(".hh-c>span").forEach(function(s,i){ s.style.setProperty("--i",i) });

  /* Grands titres : mot à mot */
  q("main .t-xl, main .t-h2, .pb-end").forEach(function(t){ split(t,"word"); io.observe(t) });
  /* « PROBLÉMATIQUES » : lettre à lettre */
  q(".pb-t em").forEach(function(t){ split(t,"char") }); q(".pb-t").forEach(function(t){ t.classList.remove("fade"); t.classList.add("split"); io.observe(t) });
  /* Citation : mot à mot */
  q(".quote blockquote").forEach(function(t){ split(t,"word"); io.observe(t) });

  /* Images : rideau + léger zoom arrière */
  q(".door .ph, .card .ph, .intro figure .ph, .vg .tile").forEach(function(p){ p.classList.add("cur"); var w=p.parentElement; w._cur=p; io.observe(w) });
  q(".pf").forEach(function(pf){ var m=pf.querySelector(".pf-m"), t=pf.querySelector(".pf-t"); m.classList.add("cur"); split(t,"word"); var o2=new IntersectionObserver(function(es){ if(es[0].isIntersecting){ pf.classList.add("on"); m.classList.add("on"); t.classList.add("on"); o2.disconnect() } },{threshold:.25}); o2.observe(pf) });
  /* Listes : cascade */
  q(".solv").forEach(function(v){ var t=v.querySelector(".solv-t"); split(t,"char"); var ob=new IntersectionObserver(function(es){ if(es[0].isIntersecting){ v.classList.add("on"); t.classList.add("on"); ob.disconnect() } },{threshold:.35}); ob.observe(v) });
  q(".band").forEach(function(b){ var h=b.querySelector(".band-h"); if(h){ split(h,"word") } var w=b.parentElement.parentElement; w._cur=b; io.observe(w); var ob=new MutationObserver(function(){ if(b.classList.contains("on")&&h){ h.classList.add("on"); ob.disconnect() } }); ob.observe(b,{attributes:true,attributeFilter:["class"]}) });
  q(".doors, .cards, .vign, .rows, .cityg, .faq, .figs, .logos").forEach(function(l){ l.classList.add("casc"); [].forEach.call(l.children,function(c,i){ c.style.setProperty("--k",i%6) }); io.observe(l) });

  /* Chiffres clés : compteur */
  q(".figs b").forEach(function(b){
    var raw=b.textContent, m=raw.match(/^([\d]+)(,(\d))?(.*)$/); if(!m) return;
    var target=parseFloat(m[1]+(m[3]?"."+m[3]:"")), dec=m[3]?1:0, suf=m[4];
    var o=new IntersectionObserver(function(es){ if(!es[0].isIntersecting) return; o.disconnect(); var t0=null;
      (function step(t){ if(!t0) t0=t; var k=Math.min(1,(t-t0)/1600), e=1-Math.pow(1-k,3); b.textContent=(target*e).toFixed(dec).replace(".",",")+suf; if(k<1) requestAnimationFrame(step) })(performance.now()) },{threshold:.6});
    b.textContent=(0).toFixed(dec).replace(".",",")+suf; o.observe(b);
  });
})();

/* ---------- Accueil : problématiques en défilement fixe (une crainte par écran) ---------- */
(function(){
  var fx=document.querySelector(".fx"); if(!fx) return;
  var sl=[].slice.call(fx.querySelectorAll(".fx-s")), bg=[].slice.call(fx.querySelectorAll(".fx-bg")), dots=[].slice.call(fx.querySelectorAll(".fx-dots li")), bar=fx.querySelector(".fx-bar i");
  var n=sl.length, cur=0, tick=false;
  function set(i){ if(i===cur) return; sl[cur].classList.remove("on"); sl[cur].classList.add("out"); var prev=sl[cur]; setTimeout(function(){ prev.classList.remove("out") },700);
    bg[cur].classList.remove("on"); if(dots[cur]) dots[cur].classList.remove("on"); cur=i; sl[i].classList.add("on"); bg[i].classList.add("on"); if(dots[i]) dots[i].classList.add("on") }
  function upd(){ tick=false; var r=fx.getBoundingClientRect(), h=fx.offsetHeight-window.innerHeight; var p=Math.max(0,Math.min(1,-r.top/(h||1)));
    set(Math.min(n-1,Math.floor(p*n*0.9999))); if(bar) bar.style.transform="scaleX("+p+")" }
  window.addEventListener("scroll",function(){ if(!tick){ tick=true; requestAnimationFrame(upd) } },{passive:true});
  window.addEventListener("resize",upd); upd();
})();

/* ---------- Accueil : fil d'Ariane vertical (section active, couleur sur fonds sombres) ---------- */
(function(){
  var nav=document.querySelector(".snav"); if(!nav) return;
  var links=[].slice.call(nav.querySelectorAll("a")), secs=links.map(function(a){ return document.getElementById(a.getAttribute("href").slice(1)) });
  var tick=false;
  function upd(){ tick=false; var mid=window.innerHeight*.45, act=-1;
    secs.forEach(function(s,i){ if(s&&s.getBoundingClientRect().top<=mid) act=i });
    links.forEach(function(a,i){ a.classList.toggle("on",i===act) });
    document.body.classList.toggle("snav-on",act>=0&&!document.body.classList.contains("menu-open"));
    var r=nav.getBoundingClientRect(), x=r.left+r.width/2, y=r.top+r.height/2, dark=false;
    nav.style.pointerEvents="none"; var el=document.elementFromPoint(x,y); nav.style.pointerEvents="";
    while(el&&el!==document.body){ if(el.classList&&(el.classList.contains("on-dark")||el.classList.contains("fx")||el.classList.contains("fx-st")||el.classList.contains("solv")||el.classList.contains("cta-band")||el.tagName==="FOOTER")){ dark=true; break } el=el.parentElement }
    nav.classList.toggle("light",dark);
  }
  window.addEventListener("scroll",function(){ if(!tick){ tick=true; requestAnimationFrame(upd) } },{passive:true});
  window.addEventListener("resize",upd); upd();
})();

/* ---------- Vidéos légères : chargement et lecture seulement à l'écran ---------- */
(function(){
  var vids=[].slice.call(document.querySelectorAll("video.lazy-v")); if(!vids.length) return;
  var RM=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  function load(v){ if(v.dataset.ok) return; v.querySelectorAll("source[data-src]").forEach(function(s){ s.src=s.getAttribute("data-src") }); v.load(); v.dataset.ok=1 }
  if(RM||!("IntersectionObserver" in window)) return;
  var o=new IntersectionObserver(function(es){ es.forEach(function(e){ var v=e.target; if(e.isIntersecting){ load(v); var p=v.play(); if(p&&p.catch) p.catch(function(){}) } else v.pause() }) },{rootMargin:"200px 0px"});
  vids.forEach(function(v){ o.observe(v) });
})();

/* ---------- Accueil : problématiques en vignettes (défilement auto, survol, clic, clavier) ---------- */
(function(){
  var acc=document.querySelector(".acc"); if(!acc) return;
  var it=[].slice.call(acc.querySelectorAll(".acc-i")), cur=0, T=5500, timer=null, inView=false;
  var RM=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  acc.style.setProperty("--acc-t",T+"ms");
  function set(i){ if(i===cur) return; it[cur].classList.remove("on"); it[cur].setAttribute("aria-expanded","false"); cur=i; it[i].classList.add("on"); it[i].setAttribute("aria-expanded","true");
    if(acc.classList.contains("run")){ acc.classList.remove("run"); void acc.offsetWidth; acc.classList.add("run") } }
  function start(){ stop(); if(RM||!inView) return; acc.classList.add("run"); acc.classList.remove("hold"); timer=setInterval(function(){ set((cur+1)%it.length) },T) }
  function stop(){ if(timer){ clearInterval(timer); timer=null } }
  it.forEach(function(el,i){
    el.addEventListener("mouseenter",function(){ if(window.matchMedia("(hover:hover)").matches){ set(i); stop(); acc.classList.add("hold") } });
    el.addEventListener("click",function(){ set(i); start() });
    el.addEventListener("focus",function(){ set(i); stop(); acc.classList.add("hold") });
    el.addEventListener("keydown",function(e){ if(e.key==="ArrowRight"||e.key==="ArrowDown"){ e.preventDefault(); it[(i+1)%it.length].focus() } if(e.key==="ArrowLeft"||e.key==="ArrowUp"){ e.preventDefault(); it[(i-1+it.length)%it.length].focus() } });
  });
  acc.addEventListener("mouseleave",start);
  if("IntersectionObserver" in window){ new IntersectionObserver(function(es){ inView=es[0].isIntersecting; if(inView){ acc.classList.add("in"); start() } else stop() },{threshold:.3}).observe(acc) } else { acc.classList.add("in") }
})();

/* ---------- Accueil : « Plusieurs problématiques », slider en zoom (auto, points, glissé, clavier) ---------- */
(function(){
  var sec=document.querySelector(".pbs"); if(!sec) return;
  if(window.matchMedia("(prefers-reduced-motion: reduce)").matches||!("IntersectionObserver" in window)) return;
  var box=sec.querySelector(".pbs-w"), w=[].slice.call(sec.querySelectorAll(".pw")), n=w.length, cur=0, T=1900, timer=null, inView=false, hold=false;
  sec.classList.add("zs"); sec.style.setProperty("--zs-t",T+"ms");
  var nav=document.createElement("div"); nav.className="zs-d"; nav.setAttribute("role","group"); nav.setAttribute("aria-label","Problématiques");
  var dots=w.map(function(el,i){ var b=document.createElement("button"); b.type="button"; b.setAttribute("aria-label",el.textContent); b.innerHTML="<i></i>"; b.addEventListener("click",function(){ set(i); start() }); nav.appendChild(b); return b });
  box.parentNode.insertBefore(nav,box.nextSibling);
  function paint(){ w.forEach(function(el,i){ el.classList.toggle("on",i===cur); el.setAttribute("aria-hidden",i===cur?"false":"true"); dots[i].classList.toggle("on",i===cur); dots[i].setAttribute("aria-current",i===cur?"true":"false") }) }
  function set(i){ i=(i+n)%n; if(i===cur) return; var old=w[cur]; w.forEach(function(el){ el.classList.remove("out") }); old.classList.add("out"); cur=i; paint(); setTimeout(function(){ old.classList.remove("out") },1000) }
  function stop(){ clearInterval(timer); timer=null; sec.classList.remove("run") }
  function start(){ stop(); if(!inView||hold) return; void sec.offsetWidth; sec.classList.add("run"); timer=setInterval(function(){ set(cur+1) },T) }
  function pause(v){ hold=v; if(v) stop(); else start() }
  [box,nav].forEach(function(z){
    z.addEventListener("pointerenter",function(e){ if(e.pointerType==="mouse") pause(true) });
    z.addEventListener("pointerleave",function(e){ if(e.pointerType==="mouse") pause(false) });
  });
  nav.addEventListener("focusin",function(){ if(nav.querySelector(":focus-visible")) pause(true) });
  nav.addEventListener("focusout",function(){ pause(false) });
  var x0=null,y0=0;
  box.addEventListener("touchstart",function(e){ x0=e.touches[0].clientX; y0=e.touches[0].clientY },{passive:true});
  box.addEventListener("touchend",function(e){ if(x0===null) return; var dx=e.changedTouches[0].clientX-x0, dy=e.changedTouches[0].clientY-y0; x0=null; if(Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)){ set(cur+(dx<0?1:-1)); start() } },{passive:true});
  paint();
  new IntersectionObserver(function(es){ inView=es[es.length-1].isIntersecting; if(inView){ sec.classList.add("in"); start() } else stop() },{threshold:.3}).observe(sec);
})();

/* ---------- Accueil : solutions 01-04 interactives (auto, survol, clic, clavier) ---------- */
(function(){
  var ol=document.querySelector(".sola"); if(!ol) return;
  var it=[].slice.call(ol.querySelectorAll(".sa")), cur=0, T=4800, timer=null, inView=false;
  var RM=window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  ol.style.setProperty("--sa-t",T+"ms");
  function set(i){ if(i===cur) return; it[cur].classList.remove("on"); it[cur].setAttribute("aria-expanded","false"); cur=i; it[i].classList.add("on"); it[i].setAttribute("aria-expanded","true");
    if(ol.classList.contains("run")){ ol.classList.remove("run"); void ol.offsetWidth; ol.classList.add("run") } }
  function stop(){ if(timer){ clearInterval(timer); timer=null } }
  function start(){ stop(); if(RM||!inView) return; ol.classList.add("run"); ol.classList.remove("hold"); timer=setInterval(function(){ set((cur+1)%it.length) },T) }
  it.forEach(function(el,i){
    el.addEventListener("mouseenter",function(){ if(window.matchMedia("(hover:hover)").matches){ set(i); stop(); ol.classList.add("hold") } });
    el.addEventListener("click",function(){ set(i); start() });
    el.addEventListener("focus",function(){ set(i); stop(); ol.classList.add("hold") });
    el.addEventListener("keydown",function(e){ if(e.key==="ArrowDown"){ e.preventDefault(); it[(i+1)%it.length].focus() } if(e.key==="ArrowUp"){ e.preventDefault(); it[(i-1+it.length)%it.length].focus() } });
  });
  ol.addEventListener("mouseleave",start);
  if("IntersectionObserver" in window){ new IntersectionObserver(function(es){ inView=es[0].isIntersecting; if(inView){ ol.classList.add("in"); start() } else stop() },{threshold:.3}).observe(ol) }
})();

/* ---------- Page Hôtels : attentes / réponses révélées ligne par ligne ---------- */
(function(){
  var rows=[].slice.call(document.querySelectorAll(".hx")); if(!rows.length) return;
  if(!("IntersectionObserver" in window)||window.matchMedia("(prefers-reduced-motion: reduce)").matches){ rows.forEach(function(r){ r.classList.add("in") }); return }
  var o=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add("in"); o.unobserve(e.target) } }) },{rootMargin:"0px 0px -15% 0px"});
  rows.forEach(function(r){ o.observe(r) });
})();

/* ---------- Prise de rendez-vous : bouton flottant + sujet prérempli ---------- */
(function(){
  var b=document.body, fab=document.querySelector(".rdv-fab");
  if(fab){ var t=false; var upd=function(){ t=false; var y=window.scrollY, nearEnd=(window.innerHeight+y)>=(document.documentElement.scrollHeight-220); b.classList.toggle("rdv-on",y>window.innerHeight*.7&&!nearEnd) };
    window.addEventListener("scroll",function(){ if(!t){ t=true; requestAnimationFrame(upd) } },{passive:true}); upd() }
  var suj=document.getElementById("c-suj");
  if(suj&&/[?&]sujet=rdv/.test(location.search)&&!suj.value){ suj.value="Prise de rendez-vous (sur place ou en visio)"; var m=document.getElementById("c-msg"); if(m&&!m.value) m.placeholder="Vos disponibilités et quelques mots sur votre projet." }
})();

/* Duos : apparition + illustrations Sud (Lottie, chargées à la demande) */
(function(){
  var d=[].slice.call(document.querySelectorAll(".duo")); if(!d.length) return;
  var src=(document.currentScript&&document.currentScript.src)||"", base=src.replace(/js\/mh\.js.*$/,""), still=window.matchMedia("(prefers-reduced-motion: reduce)").matches, lib=null, data={};
  function loadLib(){ if(lib) return lib; lib=new Promise(function(ok,ko){ if(window.lottie) return ok(window.lottie); var s=document.createElement("script"); s.src=base+"js/vendor/lottie_light.min.js"; s.onload=function(){ ok(window.lottie) }; s.onerror=ko; document.head.appendChild(s) }); return lib }
  function json(n){ return data[n]||(data[n]=fetch(base+"lottie/"+n+".json").then(function(r){ return r.json() })) }
  function play(box){
    [].slice.call(box.querySelectorAll("[data-lottie]")).forEach(function(el,i){
      Promise.all([loadLib(),json(el.getAttribute("data-lottie"))]).then(function(r){
        var a=r[0].loadAnimation({container:el,renderer:"svg",loop:false,autoplay:false,animationData:JSON.parse(JSON.stringify(r[1])),rendererSettings:{preserveAspectRatio:"xMidYMid meet"}});
        var m=(r[1].markers||[])[0], lo=m?m.tm:0, hi=r[1].op;
        if(still){ a.goToAndStop(lo,true); return }
        a.addEventListener("complete",function(){ a.loop=true; a.playSegments([lo,hi],true) });
        setTimeout(function(){ a.playSegments([0,hi],true) },300+i*450);
        if("IntersectionObserver" in window){ new IntersectionObserver(function(es){ es.forEach(function(e){ e.isIntersecting?a.play():a.pause() }) }).observe(el) }
      }).catch(function(){});
    });
  }
  if(!("IntersectionObserver" in window)){ d.forEach(function(x){ x.classList.add("mat-on"); play(x) }); return }
  var o=new IntersectionObserver(function(es){ es.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add("mat-on"); play(e.target); o.unobserve(e.target) } }) },{threshold:.2});
  d.forEach(function(x){ o.observe(x) });
})();

/* Titres : jamais de débordement horizontal, quel que soit l'écran */
(function(){
  var SEL="h1:not(.label),h2,h3,.hh-t,.pbs-t,.t-xl,.t-h2,.t-h3,.band-h,.pb-t,.fx-t,.fx-i,.acc-w span,.pf-t,.sa-t,.solv-t,.prose h2";
  function fit(){
    document.querySelectorAll(SEL).forEach(function(e){
      if(!e.offsetParent&&getComputedStyle(e).position!=="fixed") return;
      if(e.querySelector(".hh-t,.fx-t,.fx-i,.band-h,.t-xl,.t-h2")) return;
      e.style.fontSize="";
      var ani=e.classList.contains("pbs-t")?[].slice.call(e.children):[], old=ani.map(function(c){ var v=c.style.letterSpacing; c.style.letterSpacing=".04em"; return v });
      var cs=getComputedStyle(e), fs=parseFloat(cs.fontSize);
      var avail=Infinity, p=e.parentElement, lv=0;
      while(p&&p!==document.body&&lv<5){ var pc=getComputedStyle(p); if(pc.display!=="inline"&&pc.display!=="contents"){ avail=Math.min(avail,p.clientWidth-parseFloat(pc.paddingLeft)-parseFloat(pc.paddingRight)) } p=p.parentElement; lv++ }
      avail=Math.min(avail,document.documentElement.clientWidth-16);
      var need=Math.max(e.scrollWidth,e.getBoundingClientRect().width);
      [].forEach.call(e.querySelectorAll(".sw,:scope>span"),function(w){ need=Math.max(need,w.getBoundingClientRect().width) });
      if(cs.whiteSpace!=="nowrap"&&!e.querySelector(".sw")){
        // mot le plus long (titres non découpés)
        var words=(e.textContent||"").split(/[ \t\n\r]+/);
        need=Math.max(need, longest(e,words,cs));
      }
      if(avail>0&&need>avail+1) e.style.fontSize=Math.max(12,fs*avail/need*.97)+"px";
      ani.forEach(function(c,i){ c.style.letterSpacing=old[i] });
    });
  }
  var cv=document.createElement("canvas").getContext("2d");
  function longest(e,words,cs){
    cv.font=cs.fontStyle+" "+cs.fontWeight+" "+cs.fontSize+" "+cs.fontFamily;
    var ls=parseFloat(cs.letterSpacing)||0, m=0, up=cs.textTransform==="uppercase";
    words.forEach(function(w){ if(!w) return; if(up) w=w.toUpperCase(); m=Math.max(m,cv.measureText(w).width+ls*w.length) });
    return m;
  }
  var t; function later(){ clearTimeout(t); t=setTimeout(fit,120) }
  window.addEventListener("resize",later);
  window.addEventListener("load",fit);
  if(document.fonts&&document.fonts.ready) document.fonts.ready.then(fit);
  setTimeout(fit,50);
})();

/* ---------- Accueil : villes en bandeau défilant (pause au survol, au toucher et au clavier) ---------- */
(function(){
  var ul=document.querySelector(".cityg"); if(!ul) return;
  var RM=window.matchMedia("(prefers-reduced-motion: reduce)").matches, n=ul.children.length, box=document.createElement("div");
  box.className="cityb"; ul.parentNode.insertBefore(box,ul); box.appendChild(ul);
  [].slice.call(ul.children).forEach(function(li){ li.classList.remove("fade") });
  if(RM) return;
  [0,1].forEach(function(){ [].slice.call(ul.children,0,n).forEach(function(li){ var c=li.cloneNode(true); c.setAttribute("aria-hidden","true"); c.querySelectorAll("a").forEach(function(a){ a.tabIndex=-1 }); ul.appendChild(c) }) });
  var pos=0, last=0, hold=false, seen=false, t=null;
  function span(){ return ul.children[n].offsetLeft-ul.children[0].offsetLeft }
  function pause(){ clearTimeout(t); hold=true }
  function resume(d){ clearTimeout(t); t=setTimeout(function(){ pos=box.scrollLeft; hold=false },d) }
  box.addEventListener("mouseenter",pause); box.addEventListener("mouseleave",function(){ resume(200) });
  box.addEventListener("touchstart",pause,{passive:true}); box.addEventListener("touchend",function(){ resume(2500) },{passive:true}); box.addEventListener("touchcancel",function(){ resume(2500) },{passive:true});
  box.addEventListener("focusin",pause); box.addEventListener("focusout",function(){ resume(800) });
  function step(now){
    var dt=Math.min(now-last,60); last=now; if(!seen) return;
    if(!hold){ pos+=dt*.045; var w=span(); if(pos>=w) pos-=w; box.scrollLeft=pos }
    requestAnimationFrame(step);
  }
  new IntersectionObserver(function(es){ var v=es[es.length-1].isIntersecting; if(v&&!seen){ seen=true; last=performance.now(); requestAnimationFrame(step) } else if(!v) seen=false }).observe(box);
})();

/* ---------- Pages villes : estimation de budget à partir des prix publiés ---------- */
(function(){
  var f=document.getElementById("estim"); if(!f) return;
  var out=f.querySelector("[data-total]"), det=f.querySelector("[data-detail]"), n=f.querySelector("[name=e-nb]"), nl=f.querySelector("[data-jauge]"), last="";
  var eur=function(v){ return v.toLocaleString("fr-FR")+" € HT" };
  function calc(){
    var a=f.querySelector("[name=e-act]:checked"), q=Math.max(1,parseInt(n.value,10)||1), min=+a.dataset.min, max=+a.dataset.max, pers=a.dataset.u==="p";
    var hors=min&&(q<min||q>max), t=pers?q*a.dataset.p:+a.dataset.p, l=[a.value+" : "+eur(t)];
    f.querySelectorAll("[name=e-opt]:checked").forEach(function(o){ var v=(o.dataset.u==="p"?q:1)*o.dataset.p; t+=v; l.push(o.value+" : "+eur(v)) });
    nl.textContent=hors?"Cette formule est prévue pour "+min+" à "+max+" personnes : Mathilde vous proposera une adaptation.":"";
    out.textContent="à partir de "+eur(t); det.textContent=l.join(" · ");
    last="Estimation du site pour "+q+" personnes : "+l.join(" ; ")+". Total à partir de "+eur(t)+".";
  }
  f.addEventListener("input",calc); f.addEventListener("submit",function(e){ e.preventDefault() });
  f.querySelector("[data-add]").addEventListener("click",function(){ var m=document.getElementById("v-msg"); m.value=(m.value.replace(/Estimation du site pour[^]*?Total à partir de [^.]*\./,"").trim()+"\n"+last).trim(); document.getElementById("demande").scrollIntoView({behavior:window.matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"}); document.getElementById("v-nom").focus({preventScroll:true}) });
  calc(); f.closest("section").hidden=false;
})();
