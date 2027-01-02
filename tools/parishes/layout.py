"""Page layout shared by every parish page: one 1048 px column (the width of the site header), photo hero, service calendar,
shaded photo bands, framed gallery with a full-screen viewer, and the parish's own footer.

Photos and videos of a parish: tools/parishes/photos.json, files in parish/media/<slug>/ (see tools/parishes/import_media.py).
Week calendar: feasts and fasting come from calendar-data/brief/<lang>.js (written by write_brief), Russian-tradition parishes only.
"""
import datetime, glob, html, json, os, re, subprocess
import design
from layout_i18n import NEW, STR

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
JULIAN = {"ru", "rocor"}   # parishes whose feasts are those of the site's church calendar
VER = "1"
_ph = None


def esc(s):
    return html.escape(s or "", quote=True)


def local_media(slug):
    global _ph
    if _ph is None:
        f = os.path.join(HERE, "photos.json")
        _ph = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    return _ph.get(slug, {})


def cleared(rec):
    """photos appear only when their source is marked "cleared": true in permissions.json; PREVIEW=1 shows them in a local build"""
    src = json.load(open(os.path.join(HERE, "permissions.json"), encoding="utf-8"))["sources"].get(rec.get("source") or "drive-folder", {})
    return bool(src.get("cleared")) or os.environ.get("PREVIEW") == "1"


CSS = """<style id="parishcss">
html,body{overflow-x:clip}
main.parish{display:block}
.pw{width:min(100% - 32px,1048px);margin-inline:auto}
.pbrand svg{width:20px!important;height:24px!important}.pbrand .ru{white-space:normal!important;max-width:15em;line-height:1.12;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.pbrand .en{display:none!important}
@media(max-width:760px){.pbrand .bt{display:flex!important}.pbrand .ru{max-width:11em;font-size:.8rem}}@media(max-width:420px){.pbrand .ru{max-width:8.5em;font-size:.74rem}}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:12px 18px;font:600 .9rem/1.2 var(--sans);text-decoration:none;border:1px solid var(--gold);transition:.15s;cursor:pointer}
.btn.pri{background:var(--gold-text);color:#FDFBF7;border-color:var(--gold-text)}.btn.pri:hover{background:#5f4719}
.btn.gho{background:var(--raised);color:var(--ink)}.btn.gho:hover{background:#EDE4D7}
.btn svg{width:16px;height:16px;flex:none}
.ctas{display:flex;flex-wrap:wrap;gap:10px;margin:18px 0 0}
.muted{color:var(--ink-2)}
.note{font-size:.86rem;line-height:1.6;color:var(--ink-2);margin-top:12px;max-width:72ch}
a:focus-visible,button:focus-visible{outline:2px solid var(--acc-deep);outline-offset:3px}
/* hero */
.phx{position:relative;isolation:isolate;overflow:hidden;color:#F4EFE6;background:#14110F;display:flex;flex-direction:column;justify-content:flex-end;min-height:min(80vh,720px);padding:0 0 124px;border-bottom:1px solid var(--gold)}
.phx.nophoto{min-height:0}
.phx>.bg,.phx>.hv{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover;object-position:center 42%}
.phx>.hv{opacity:0;transition:opacity 1.4s}.phx>.hv.on{opacity:1}
.phx::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(18,15,13,.62) 0%,rgba(18,15,13,.30) 32%,rgba(16,13,11,.62) 66%,rgba(14,12,10,.94) 100%),linear-gradient(90deg,rgba(16,13,11,.78) 0%,rgba(16,13,11,.30) 60%,transparent 100%)}
[dir=rtl] .phx::before{background:linear-gradient(180deg,rgba(18,15,13,.62) 0%,rgba(18,15,13,.30) 32%,rgba(16,13,11,.62) 66%,rgba(14,12,10,.94) 100%),linear-gradient(270deg,rgba(16,13,11,.78) 0%,rgba(16,13,11,.30) 60%,transparent 100%)}
.phx.nophoto::before{background:radial-gradient(120% 90% at 50% 118%,rgba(191,162,121,.30) 0%,rgba(191,162,121,.10) 34%,transparent 62%),radial-gradient(80% 60% at 50% -10%,color-mix(in srgb,var(--acc-mid) 38%,transparent) 0%,transparent 60%),rgba(27,25,23,.86)}
.phx .bgorn{position:absolute;inset:0;z-index:-2;opacity:.55}.phx .bgorn svg{width:100%;height:100%;display:block}
.phx .crumb{padding:18px 0 clamp(48px,13vh,140px)}.phx .crumb,.phx .crumb a{color:#CFC5B8}
.phx .xc{width:40px;height:56px;display:block;margin:0 0 18px -8px}[dir=rtl] .phx .xc{margin:0 -8px 18px 0}
.phx .kicker{display:block;margin:0;font:500 .82rem/1.5 var(--sans);letter-spacing:.02em;text-transform:none;color:var(--gold)}
.phx h1{font:500 clamp(2.3rem,6vw,4.3rem)/1.05 var(--serif);color:#F7F3EC;margin:10px 0 12px;max-width:17ch;text-wrap:balance}
.phx .where{font-size:1.16rem;line-height:1.5;color:#E3DACB}
.phx .btn.pri{background:var(--gold);border-color:var(--gold);color:#231d10}.phx .btn.pri:hover{background:#cbb188}
.phx .btn.gho{background:rgba(24,20,16,.5);color:#F4EFE6;border-color:rgba(191,162,121,.7)}.phx .btn.gho:hover{background:rgba(24,20,16,.8)}
.phx .st{display:flex;flex-wrap:wrap;gap:4px 18px;align-items:center;margin-top:16px;font-size:.84rem;line-height:1.5;color:#CFC5B8}.phx .st a{color:#E3DACB;text-underline-offset:3px;padding:6px 0}
.phx .pcred{position:absolute;inset-inline-end:16px;bottom:84px;max-width:min(520px,60%);font-size:.7rem;line-height:1.4;color:#B7ADA0;text-align:end}.phx .pcred a{color:#CFC5B8}
.hvb{position:absolute;inset-inline-end:16px;top:16px;width:44px;height:44px;display:none;align-items:center;justify-content:center;background:rgba(24,20,16,.6);border:1px solid rgba(191,162,121,.7);color:#F4EFE6;cursor:pointer}
.hvb.on{display:flex}.hvb svg{width:18px;height:18px}.hvb .pl,.hvb.off .pa{display:none}.hvb.off .pl{display:block}
/* facts strip */
.visit{position:relative;z-index:2;margin-top:-72px;display:grid;grid-template-columns:repeat(3,1fr);background:var(--raised);border:1px solid var(--gold)}
.visit>div{padding:22px 24px;min-width:0}.visit>div+div{border-inline-start:1px solid var(--hairline)}
.visit b{display:block;font:600 .84rem/1.3 var(--sans);color:var(--acc-deep);margin-bottom:7px}
.visit p{font-size:.95rem;line-height:1.55;overflow-wrap:anywhere}.visit p+p{margin-top:4px}.visit .t{font-weight:600;font-variant-numeric:tabular-nums}
/* sections */
.ps{padding:clamp(44px,6vw,72px) 0 0}.ps:last-of-type{padding-bottom:clamp(44px,6vw,72px)}
.ps h2,.pb h2{font:500 clamp(1.65rem,3.4vw,2.3rem)/1.16 var(--serif);letter-spacing:-.005em;margin:0 0 20px;text-wrap:balance}
.ps h2::after{content:"";display:block;width:44px;height:1px;background:var(--acc-mid);margin-top:14px}
.ps h3{font:500 1.3rem/1.25 var(--serif);margin:0 0 12px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:28px 44px;align-items:start}.two>*{min-width:0}
.two.about{grid-template-columns:1.08fr .92fr}
.parish .lead{font:400 1.24rem/1.58 var(--serif);color:var(--ink);margin:0 0 16px;max-width:none}
.about p+p{margin-top:12px}
.ark{margin:0;background:var(--raised);padding:14px;border:1px solid var(--gold)}.ark img{display:block;width:100%;height:auto}
.ark .crop{aspect-ratio:4/3;object-fit:cover}
.cred{display:block;font-size:.74rem;line-height:1.45;color:var(--ink-2);margin-top:8px}.cred a{color:var(--ink-2)}
/* service calendar */
.cal{background:var(--raised);border:1px solid var(--gold)}
.cal .bar{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:12px 16px;border-bottom:1px solid var(--hairline)}
.cal .bar b{font:500 1.18rem/1.3 var(--serif);text-align:center}
.cal .bar button{width:44px;height:44px;border:1px solid var(--hairline);background:var(--page);color:var(--ink);font:400 1.3rem/1 var(--sans);cursor:pointer}.cal .bar button:hover{border-color:var(--gold)}.cal .bar button[disabled]{opacity:.35;cursor:default}
dialog.lb button{direction:ltr}
.cal ol{list-style:none;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));margin:0;padding:0}
.cal li{min-width:0;border-inline-start:1px solid var(--hairline);display:flex}.cal li:first-child{border-inline-start:0}
.cal .d{flex:1;min-width:0;display:flex;flex-direction:column;gap:8px;padding:14px 12px 16px;min-height:196px;text-decoration:none;color:var(--ink)}
.cal a.d:hover{background:var(--acc-wash)}
.cal .wd{display:block;font:500 .78rem/1.3 var(--sans);color:var(--ink-2)}.cal .dn{display:block;font:500 1.6rem/1.1 var(--serif);font-variant-numeric:lining-nums}
.cal li.sun .dn{color:var(--acc-deep)}
.cal li.now{background:var(--acc-wash);box-shadow:inset 0 3px 0 var(--acc-deep)}
.cal .fe{font-size:.8rem;line-height:1.42;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:5;-webkit-box-orient:vertical;overflow:hidden}
.cal .fa{margin-top:auto;display:flex;align-items:flex-start;gap:6px;font-size:.74rem;line-height:1.35;color:var(--ink-2)}.cal .fa i{flex:none;width:8px;height:8px;border-radius:50%;margin-top:.3em;background:#BFA279}
.cal .fa.strict i{background:#5B2C44}.cal .fa.light i{background:#4E8A63}.cal .fa.fish i{background:#2E5C8A}
.cal .sv{font-size:.8rem;line-height:1.4;border-inline-start:2px solid var(--acc-deep);padding-inline-start:8px}.cal .sv b{display:block;font-variant-numeric:tabular-nums}
.cal .ft{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:10px 20px;border-top:1px solid var(--hairline);padding:14px 16px;font-size:.92rem;line-height:1.5}
.cal .ft p{max-width:62ch}
.svc{list-style:none;padding:0;margin:0;border:1px solid var(--gold);background:var(--raised)}
.svc li{display:grid;grid-template-columns:minmax(0,1.3fr) 72px minmax(0,1.6fr);gap:14px;padding:13px 18px;border-top:1px solid var(--hairline)}.svc li:first-child{border-top:0}
.svc .t{font-weight:600;font-variant-numeric:tabular-nums}
/* dark photo bands */
.pb{position:relative;isolation:isolate;overflow:hidden;margin-top:clamp(48px,6vw,76px);padding:clamp(48px,6vw,76px) 0;background:#14110F;color:#F4EFE6}
.pb>.bg{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover}
.pb>.bgorn{position:absolute;inset:0;z-index:-2;opacity:.16}.pb>.bgorn svg{width:100%;height:100%;display:block}
.pb::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(17,15,13,.90),rgba(17,15,13,.74) 45%,rgba(17,15,13,.90))}
.pb.plain::before{background:none}
.pb h2{color:#F7F3EC}.pb h2::after{content:"";display:block;width:44px;height:1px;background:var(--gold);margin-top:14px}
.facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:rgba(191,162,121,.38);border:1px solid rgba(191,162,121,.5);margin:0}
.facts>div{background:rgba(22,18,15,.90);padding:18px 20px;min-width:0}.facts dt{font-size:.82rem;line-height:1.4;color:var(--gold)}.facts dd{margin:5px 0 0;font-size:1rem;line-height:1.5;overflow-wrap:anywhere}
.reslinks{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px}
.reslinks a{display:block;border:1px solid rgba(191,162,121,.5);background:rgba(22,18,15,.72);padding:18px 16px;text-decoration:none;color:#F4EFE6}
.reslinks a:hover{border-color:var(--gold);background:rgba(22,18,15,.92)}
.reslinks b{display:block;font:500 1.1rem/1.25 var(--serif);color:var(--gold);margin-bottom:6px}.reslinks span{display:block;font-size:.86rem;line-height:1.5;color:#D8CEC1}
/* gallery */
.gal{display:flex;flex-wrap:wrap;gap:12px}.gal::after{content:"";flex:999 1 0;height:0;margin-inline-start:-12px}
.gal button{flex:calc(var(--r)*100) 1 calc(var(--r)*236px);height:250px;min-width:0;padding:7px;background:var(--raised);border:1px solid var(--gold);cursor:zoom-in}
.gal button:hover{border-color:var(--acc-deep)}
.gal img{display:block;width:100%;height:100%;object-fit:cover}
.gal.few button{height:320px;flex-basis:calc(var(--r)*300px)}.gal.few::after{display:none}
.gal.cut>:nth-child(n+13){display:none}
dialog.lb{border:0;padding:0;margin:0;width:100vw;height:100dvh;max-width:none;max-height:none;background:rgba(16,13,11,.96);color:#F4EFE6}
dialog.lb img{position:absolute;inset:56px 16px 64px;margin:auto;max-width:calc(100vw - 32px);max-height:calc(100dvh - 120px);width:auto;height:auto}
dialog.lb button{position:absolute;width:48px;height:48px;border:1px solid rgba(191,162,121,.7);background:rgba(24,20,16,.7);color:#F4EFE6;font:400 1.5rem/1 var(--sans);cursor:pointer}
dialog.lb .x{top:10px;inset-inline-end:12px}dialog.lb .pv{bottom:10px;left:calc(50% - 90px)}dialog.lb .nx{bottom:10px;left:calc(50% + 42px)}
dialog.lb p{position:absolute;bottom:22px;left:calc(50% - 40px);width:80px;text-align:center;font-size:.86rem;line-height:1.6}
/* video */
.vids{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-start}.vids figure{flex:calc(var(--r)*100) 1 0;min-width:min(100%,calc(var(--r)*300px));max-width:max(420px,calc(var(--r)*560px))}
.vids video{display:block;width:100%;height:auto;aspect-ratio:var(--r);background:#14110F}
.yt{margin:0;background:var(--raised);border:1px solid var(--gold);padding:14px}.vids+.yt{margin-top:20px}
.vid{position:relative;aspect-ratio:16/9;background:#14110F;overflow:hidden}
.vid img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:filter .25s}
.vid .vorn{position:absolute;inset:0;background:var(--acc-deep)}.vid .vorn svg{width:100%;height:100%;display:block;opacity:.2}
.vid .go{position:absolute;inset:0;width:100%;display:grid;place-items:center;border:0;padding:0;color:#F7F3EC;cursor:pointer;text-decoration:none;background:linear-gradient(180deg,rgba(18,15,13,.10) 0%,rgba(18,15,13,.22) 42%,rgba(14,12,10,.86) 78%,rgba(14,12,10,.94) 100%)}
.vid .go:hover{background:linear-gradient(180deg,rgba(18,15,13,0) 0%,rgba(18,15,13,.06) 48%,rgba(14,12,10,.82) 100%)}
.vid .ring{width:92px;height:92px;border-radius:50%;border:1px solid var(--gold);background:rgba(20,16,13,.62);display:grid;place-items:center;outline:1px solid rgba(191,162,121,.45);outline-offset:7px;transition:background .2s}
.vid .go:hover .ring{background:rgba(122,92,40,.88)}.vid .ring svg{width:34px;height:34px;margin-inline-start:5px}[dir=rtl] .vid .ring svg{margin-inline:5px 0}
.vid .cap{position:absolute;inset-inline:0;bottom:0;padding:22px 26px 20px;display:flex;align-items:flex-end;justify-content:space-between;gap:20px;text-align:start}
.vid .cap b{display:block;font:500 clamp(1.1rem,2.3vw,1.65rem)/1.22 var(--serif);text-wrap:balance;max-width:30ch;overflow-wrap:anywhere}
.vid .cap small{display:block;font:400 .88rem/1.5 var(--sans);color:#D8CEC1;margin-top:5px}
.vid .len{flex:none;font:500 .84rem/1 var(--sans);font-variant-numeric:tabular-nums;border:1px solid rgba(191,162,121,.6);background:rgba(20,16,13,.6);padding:7px 9px}
.vid iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.yt figcaption{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:4px 24px;padding-top:12px;font-size:.84rem;line-height:1.5;color:var(--ink-2)}.yt figcaption span{display:flex;flex-wrap:wrap;gap:2px 20px}.yt figcaption a{color:var(--acc-deep);padding:6px 0;text-underline-offset:3px}
/* map, contacts */
.find{display:grid;grid-template-columns:1.45fr 1fr;background:var(--raised);border:1px solid var(--gold)}.find.nomap{grid-template-columns:1fr}
.find iframe{display:block;width:100%;height:100%;min-height:420px;border:0;background:var(--acc-wash)}
.find .side{padding:26px;display:flex;flex-direction:column;gap:18px;min-width:0}.find .ctas{margin:0}
.find .ad{font:400 1.18rem/1.5 var(--serif);overflow-wrap:anywhere}
.kv{list-style:none;margin:0;padding:0;border-top:1px solid var(--hairline)}.kv li{display:flex;justify-content:space-between;gap:6px 18px;padding:12px 0;border-bottom:1px solid var(--hairline);font-size:.95rem;line-height:1.5}
.kv li>span{color:var(--ink-2);flex:none}.kv li>div{text-align:end;overflow-wrap:anywhere;min-width:0}
.fbbox{border:1px solid var(--gold);background:var(--raised);padding:20px}.fbbox iframe{border:0;width:100%;max-width:500px;height:560px;display:block}
.fbbox .btn{margin-top:14px}
.claim{border:1px solid var(--gold);background:#F1EADF;padding:26px}.claim p{line-height:1.65}
.disc{font-size:.86rem;line-height:1.65;color:var(--ink-2);max-width:76ch}
/* the parish's own footer */
footer.pf{margin-top:0;padding:52px 0 44px;color:#B7ADA0}
footer.pf .g{display:grid;grid-template-columns:1.35fr 1fr;gap:32px 56px}
footer.pf .id{display:flex;gap:18px;align-items:flex-start}footer.pf .id>svg{width:34px;height:48px;flex:none}
footer.pf .nm{font:500 1.42rem/1.25 var(--serif);color:#F7F3EC}footer.pf .pl{font-size:.95rem;line-height:1.55;margin-top:4px;color:#D8CEC1}
footer.pf .hi{font-size:.88rem;line-height:1.65;margin-top:14px;max-width:52ch}
footer.pf address{font-style:normal;font-size:.95rem;line-height:1.7;color:#D8CEC1;overflow-wrap:anywhere}footer.pf address p+p{margin-top:4px}
footer.pf nav{margin-top:34px;padding-top:24px;border-top:1px solid var(--deep-hair)}
footer.pf .d{margin-top:20px;color:#A89E91;max-width:84ch}footer.pf .d a{color:#D8CEC1}
@media(max-width:1000px){.reslinks{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:860px){.visit,.two,.two.about,.find,footer.pf .g{grid-template-columns:minmax(0,1fr)}.visit>div+div{border-inline-start:0;border-top:1px solid var(--hairline)}.visit>div{padding:16px 18px}.find iframe{min-height:300px}
.facts{grid-template-columns:repeat(2,minmax(0,1fr))}.gal button,.gal.few button{height:170px;flex-basis:calc(var(--r)*150px)}.gal{gap:8px}.gal::after{margin-inline-start:-8px}
.cal ol{grid-template-columns:minmax(0,1fr)}.cal li{border-inline-start:0;border-top:1px solid var(--hairline)}.cal li:first-child{border-top:0}
.cal .d{display:grid;grid-template-columns:64px minmax(0,1fr);gap:4px 14px;min-height:0;padding:12px 16px}.cal .hd{grid-row:1/span 4}.cal .d>*:not(.hd){grid-column:2}.cal .fe{-webkit-line-clamp:3;font-size:.92rem}.cal .fa,.cal .sv{font-size:.84rem}.cal li.now{box-shadow:inset 3px 0 0 var(--acc-deep)}}
@media(max-width:560px){.yt{padding:8px}.vid{aspect-ratio:4/3}.vid iframe{aspect-ratio:16/9}.vid .ring{width:68px;height:68px;outline-offset:5px;margin-bottom:44px}.vid .ring svg{width:26px;height:26px}.vid .cap{padding:14px;gap:12px}.vid.on{aspect-ratio:16/9}
.phx{min-height:0;padding-bottom:82px}.phx .crumb{padding-bottom:72px}.phx .ctas .btn{width:100%;justify-content:center}.phx .pcred{position:static;margin:14px 16px 0;max-width:none}
.facts,.reslinks{grid-template-columns:minmax(0,1fr)}
.svc li{grid-template-columns:72px 1fr;gap:4px 12px}.svc .w{grid-column:1/-1;color:var(--ink-2);font-size:.88rem}.kv li{flex-direction:column}.kv li>div{text-align:start}}
@media(prefers-reduced-motion:reduce){.phx>.hv{display:none}}
</style>"""

JS = """<script>(function(){
var D=document,v=D.querySelector('.phx .hv'),b=D.querySelector('.hvb'),c=navigator.connection;
if(v&&innerWidth>=768&&!matchMedia('(prefers-reduced-motion:reduce)').matches&&!(c&&c.saveData)){var stop=false,go=function(){var p=v.play();p&&p.catch&&p.catch(function(){})};
v.src=v.getAttribute('data-src');v.addEventListener('playing',function(){v.classList.add('on');b.classList.add('on')});go();
b.addEventListener('click',function(){stop=!stop;stop?v.pause():go();b.classList.toggle('off',stop);b.setAttribute('aria-label',b.getAttribute(stop?'data-play':'data-pause'))});
if(window.IntersectionObserver)new IntersectionObserver(function(e){if(!stop)e[0].isIntersecting?go():v.pause()}).observe(v)}
var g=D.querySelector('.gal'),L=D.querySelector('dialog.lb');
if(g){var B=[].slice.call(g.querySelectorAll('button')),i=0,m=L.querySelector('img'),n=L.querySelector('p');
function show(k){i=(k+B.length)%B.length;m.src=B[i].getAttribute('data-f');m.alt=B[i].firstChild.alt;n.textContent=(i+1)+' / '+B.length}
B.forEach(function(x,k){x.addEventListener('click',function(){show(k);L.showModal()})});
L.querySelector('.x').onclick=function(){L.close()};L.querySelector('.pv').onclick=function(){show(i-1)};L.querySelector('.nx').onclick=function(){show(i+1)};
L.addEventListener('click',function(e){if(e.target===L)L.close()});L.addEventListener('close',function(){m.removeAttribute('src');B[i].focus()});
L.addEventListener('keydown',function(e){if(e.key==='ArrowLeft')show(i-1);if(e.key==='ArrowRight')show(i+1)});
var a=D.getElementById('allph');if(a)a.onclick=function(){g.classList.remove('cut');a.remove();B[12]&&B[12].focus()}}
D.addEventListener('click',function(e){var y=e.target.closest&&e.target.closest('[data-yt],[data-fb]');if(!y)return;var f=D.createElement('iframe');
if(y.hasAttribute('data-yt')){f.src='https://www.youtube-nocookie.com/embed/'+y.getAttribute('data-yt')+'?autoplay=1&rel=0';f.title=y.getAttribute('data-t');f.referrerPolicy='strict-origin-when-cross-origin';f.setAttribute('allow','autoplay; encrypted-media; picture-in-picture; fullscreen');f.setAttribute('allowfullscreen','');var w=y.parentNode;w.innerHTML='';w.classList.add('on');w.appendChild(f);f.focus()}
else{f.src='https://www.facebook.com/plugins/page.php?href='+encodeURIComponent(y.getAttribute('data-fb'))+'&tabs=timeline&width=500&height=560&small_header=true&adapt_container_width=true&hide_cover=false&show_facepile=false';f.title=y.getAttribute('data-t');f.loading='lazy';y.parentNode.replaceChild(f,y)}});
var C=D.querySelector('.cal[data-c]');if(C){var o=JSON.parse(C.getAttribute('data-c')),ol=C.querySelector('ol'),ti=C.querySelector('.bar b'),pn=C.querySelectorAll('.bar button'),F=null,off=0;
/* today where the parish is, not where the visitor is */
var t=new Date(new Date().toLocaleString('en-US',{timeZone:o.tz}));t=new Date(Date.UTC(t.getFullYear(),t.getMonth(),t.getDate()));
function day(k){return new Date(t.getTime()+k*864e5)}function iso(d){return d.toISOString().slice(0,10)}
function fm(d,x){if(o.mn)return x.weekday?o.dw[d.getUTCDay()]:!x.month?''+d.getUTCDate():(x.year?o.dy:o.dm).replace('{m}',o.mn[d.getUTCMonth()]).replace('{d}',d.getUTCDate()).replace('{y}',d.getUTCFullYear());x.timeZone='UTC';x.calendar='gregory';try{return new Intl.DateTimeFormat(o.loc,x).format(d)}catch(e){return iso(d)}}
/* ?date=YYYY-MM-DD (share-day.js) opens the seven days from that day; a link to days gone by opens the current week */
off=Math.round((Date.parse(DayShare.start(function(){return iso(t)}))-t)/864e5);if(off<0||off>63)off=0;
DayShare.button(pn[2],{kind:'week',ctx:function(){var n=D.querySelector('h1').textContent.trim();return{url:DayShare.url('#services'),title:n,text:n+' — '+D.querySelector('#services h2').textContent.trim()+' — '+ti.textContent}}});
function el(p,k,s){var e=D.createElement('span');e.className=k;e.textContent=s;p.appendChild(e);return e}
function draw(){var s=off;ol.textContent='';DayShare.sync(iso(day(s)));
ti.textContent=fm(day(s),{day:'numeric',month:'long'})+' – '+fm(day(s+6),{day:'numeric',month:'long',year:'numeric'});
for(var k=0;k<7;k++){var d=day(s+k),w=d.getUTCDay(),q=iso(d),x=F&&F[q],li=D.createElement('li'),a=D.createElement(x?'a':'div');a.className='d';if(x)a.href=o.cal+(o.cal.indexOf('?')<0?'?':'&')+'date='+q;
if(w===0)li.className='sun';if(s+k===0){li.className+=' now';li.setAttribute('aria-current','date')}
var h=el(a,'hd','');el(h,'wd',fm(d,{weekday:'short'}));el(h,'dn',fm(d,{day:'numeric'}).replace(/[^0-9\\u0660-\\u0669]/g,''));
o.sv.forEach(function(z){if(z[0].indexOf(w)<0)return;var y=el(a,'sv','');var b=D.createElement('b');b.textContent=z[1];y.appendChild(b);y.appendChild(D.createTextNode(z[2]))});
if(x){el(a,'fe',x[0]);if(x[1]){var y=el(a,'fa '+x[1],'');y.appendChild(D.createElement('i'));y.appendChild(D.createTextNode(o.fast[x[1]]))}}
li.appendChild(a);ol.appendChild(li)}
pn[0].disabled=off<=0;pn[1].disabled=off>=(F?56:21)||(F&&!F[iso(day(s+13))])}
pn[0].onclick=function(){off=Math.max(0,off-7);draw()};pn[1].onclick=function(){off+=7;draw()};draw();
if(o.data){window.pcal=function(z){F=z;draw()};var j=D.createElement('script');j.src=o.data;D.head.appendChild(j)}}
})();</script>"""

SITE_PIC = "https://orthodox.sg/og-portal.jpg"
VIDEO = json.load(open(os.path.join(HERE, "videos.json"), encoding="utf-8"))


def duration(n):
    h, m, s = n // 3600, n % 3600 // 60, n % 60
    return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)


def youtube(v, T, lang, orn=""):
    """preview picture with title, channel, date and length; YouTube's player opens in its place on a click, so nothing loads from
    the player (and no cookie is set) before that. An empty "thumb" in videos.json means every preview shows a child's face: the
    parish's ornament is shown instead. Where the owner does not allow embedding, the same card opens YouTube."""
    vid, title, ch = v
    S, m = STR[lang], VIDEO[vid]
    url = "https://www.youtube.com/watch?v=" + vid
    y, mo, d = [int(x) for x in m["date"].split("-")]
    try:
        from babel.dates import format_date
        date = format_date(datetime.date(y, mo, d), "long", locale={"zh": "zh_Hans", "zh-hant": "zh_Hant", "tl": "fil", "en": "en_GB"}.get(lang, lang))
    except ImportError:
        date = m["date"]
    inner = ('<span class="ring"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg></span><span class="cap"><span><b><bdi>%s</bdi></b><small><bdi>%s</bdi> · %s</small></span>'
             '<span class="len" dir="ltr">%s</span></span>') % (esc(title), esc(ch), esc(date), duration(m["seconds"]))
    if m["embed"]:
        go = '<button class="go" type="button" data-yt="%s" data-t="%s" aria-label="%s: %s">%s</button>' % (vid, esc(title), esc(T["videoBtn"]), esc(title), inner)
    else:
        go = '<a class="go" href="%s" target="_blank" rel="noopener" aria-label="%s: %s">%s</a>' % (url, esc(S["onYt"]), esc(title), inner)
    chan = '<a href="https://www.youtube.com/channel/%s" target="_blank" rel="noopener"><bdi>%s</bdi></a>' % (m["channel_id"], esc(ch)) if m["own"] else ""
    return ('<figure class="yt"><div class="vid">%s%s</div>'
            '<figcaption><span>%s</span><span>%s<a href="%s" target="_blank" rel="noopener">%s</a></span></figcaption></figure>') % (
        '<img src="https://i.ytimg.com/vi/%s/%s.jpg" alt="" loading="lazy" decoding="async" width="1280" height="720">' % (vid, m["thumb"]) if m["thumb"] else '<div class="vorn">%s</div>' % orn,
        go, esc(T["videoNote"]) if m["embed"] else "", chan, url, esc(S["onYt"]))


def video_ld(v, name):
    """VideoObject for search engines"""
    vid, title, ch = v
    m = VIDEO[vid]
    n = m["seconds"]
    return {"@type": "VideoObject", "name": title, "description": "%s. %s" % (title, name), "uploadDate": m["date"], "duration": "PT%dH%dM%dS" % (n // 3600, n % 3600 // 60, n % 60),
            "thumbnailUrl": "https://i.ytimg.com/vi/%s/%s.jpg" % (vid, m["thumb"]) if m["thumb"] else SITE_PIC, "embedUrl": "https://www.youtube.com/embed/" + vid, "url": "https://www.youtube.com/watch?v=" + vid,
            "publisher": {"@type": "Organization", "name": ch}}


TZ = {"Singapore": "Asia/Singapore", "Malaysia": "Asia/Kuala_Lumpur", "Indonesia": "Asia/Jakarta", "Thailand": "Asia/Bangkok", "Cambodia": "Asia/Phnom_Penh",
      "Laos": "Asia/Vientiane", "Myanmar": "Asia/Yangon", "Vietnam": "Asia/Ho_Chi_Minh", "Philippines": "Asia/Manila"}
TZ_CITY = {"jayapura": "Asia/Jayapura", "ungasan": "Asia/Makassar", "singaraja": "Asia/Makassar", "tomohon": "Asia/Makassar"}
LOC = {"my": "my-u-ca-gregory-nu-latn", "km": "km-u-ca-gregory-nu-latn", "lo": "lo-u-ca-gregory-nu-latn", "ml": "ml-u-ca-gregory-nu-latn", "zh": "zh-CN", "zh-hant": "zh-TW", "tl": "fil", "en": "en-GB", "th": "th-TH-u-ca-gregory", "ar": "ar-u-ca-gregory"}
DAYS = {"sun": [0], "sat": [6], "daily": [0, 1, 2, 3, 4, 5, 6], "sun_feast": [0], "eve_sun_feast": [6]}
_fast = None


def fast_labels(lang):
    global _fast
    if _fast is None:
        _fast = json.load(open(os.path.join(HERE, "fast_i18n.json"), encoding="utf-8"))
    f = _fast[lang]
    return {k: f["fast" + k.capitalize()] for k in ("none", "light", "fish", "strict", "free")}


def calendar(p, T, lang, up, svc_name, contact_href):
    """(html, uses feasts?) - the week, in the page column; None when there is nothing to put in it"""
    S = STR[lang]
    feasts = p["mother"] in JULIAN
    sv = [[DAYS[s["when"]], s["time"], svc_name(s)] for s in p["services"] if s["when"] in DAYS]
    if not feasts and not sv:
        return ""
    q = "" if lang == "en" else "?lang=" + lang
    data = {"loc": LOC.get(lang, lang), "tz": next((z for k, z in TZ_CITY.items() if p["slug"].startswith(k)), TZ[p["country"]]), "sv": sv, "cal": up + "calendar.html" + q}
    if lang in ("my", "km", "lo"):   # many browsers have no date names for these languages
        from babel import Locale
        L = Locale.parse(lang)
        data["mn"] = [L.months["format"]["wide"][i] for i in range(1, 13)]
        data["dw"] = [L.days["format"]["abbreviated"][(i - 1) % 7] for i in range(7)]
        data["dm"], data["dy"] = ("{m} {d}", "{y} {m} {d}") if lang == "my" else ("{d} {m}", "{d} {m} {y}")
    if feasts:
        data["data"] = "%scalendar-data/brief/%s.js?v=%s" % (up, lang, brief_ver())
        data["fast"] = fast_labels(lang)
    foot = ""
    if not p["services"]:
        foot = "<p>%s</p>" % esc(T["svcNone"])
        if contact_href:
            foot += '<a class="btn gho" href="%s"%s>%s</a>' % (esc(contact_href), ' target="_blank" rel="noopener"' if contact_href.startswith("http") else "", esc(S["askTimes"]))
    else:
        foot = "<p>%s %s</p>" % (esc(S["calNoteSvc"]), esc(T["svcCheck"]))
        if p["schedule_url"]:
            foot += '<a class="btn gho" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(p["schedule_url"]), esc(T["svcLink"]))
    return ('<script src="%sshare-day.js"></script><div class="cal" data-c="%s"><div class="bar"><button type="button" aria-label="%s"><span aria-hidden="true">‹</span></button><b aria-live="polite"></b>'
            '<button type="button" aria-label="%s"><span aria-hidden="true">›</span></button><button type="button">Share</button></div><ol></ol><div class="ft">%s</div></div>%s') % (
        up, esc(json.dumps(data, ensure_ascii=False, separators=(",", ":"))), esc(S["prevW"]), esc(S["nextW"]), foot, ('<p class="note">%s</p>' % esc(S["calNote"])) if feasts else "")


_bv = None


def brief_ver():
    global _bv
    if _bv is None:
        import hashlib
        h = hashlib.sha1()
        for f in sorted(glob.glob(os.path.join(ROOT, "calendar-data", "brief", "*.js"))):
            h.update(open(f, "rb").read())
        _bv = h.hexdigest()[:8]
    return _bv


def write_brief(langs):
    """calendar-data/brief/<lang>.js: {date: [title, fasting key]} from last month on, so a parish page loads about 10 KB, not a 5 MB month"""
    js = ("const fs=require('fs');let D={};global.calAdd=o=>Object.assign(D,o);for(const f of fs.readdirSync('calendar-data').sort())if(/^\\d{4}-\\d\\d\\.js$/.test(f))eval(fs.readFileSync('calendar-data/'+f,'utf8'));"
          "const o={};for(const d of Object.keys(D).sort())o[d]=[Object.assign({ru:D[d].titleRu},D[d].title),(D[d].fasting||{}).key||''];console.log(JSON.stringify(o))")
    D = json.loads(subprocess.run(["node", "-e", js], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    first = (datetime.date.today().replace(day=1) - datetime.timedelta(days=1)).replace(day=1).isoformat()
    from opencc import OpenCC
    cc = OpenCC("s2twp")
    os.makedirs(os.path.join(ROOT, "calendar-data", "brief"), exist_ok=True)
    for l in langs:
        o = {d: [cc.convert(t["zh"]) if l == "zh-hant" and t.get("zh") else (t.get(l) or NEW["feasts"].get(l, {}).get(d) or t["en"]), f] for d, (t, f) in D.items() if d >= first}
        open(os.path.join(ROOT, "calendar-data", "brief", l + ".js"), "w", encoding="utf-8").write("pcal(" + json.dumps(o, ensure_ascii=False, separators=(",", ":")) + ");\n")


def footer(p, T, lang, up, place, jur, mother, nav, portal):
    """the parish's own footer: its name, church, address and contacts; orthodox.sg appears as the directory it is listed in"""
    motif = design.MOTIF.get(p["mother"], "byz")
    ad = ["<p><bdi>%s</bdi></p>" % esc(p["address"])] if p["address"] else ["<p>%s</p>" % esc(T["noFixed"] if p["no_fixed"] else T["noAddress"])]
    if p["phone"]:
        ad.append('<p><a href="tel:%s" dir="ltr">%s</a></p>' % (esc(re.sub(r"[^\d+]", "", p["phone"].split("/")[0])), esc(p["phone"])))
    for e in filter(None, [x.strip() for x in (p["email"] or "").split("/")]):
        ad.append('<p><a href="mailto:%s" dir="ltr">%s</a></p>' % (esc(e), esc(e)))
    soc = [(re.sub(r"^https?://(www\.)?", "", u).rstrip("/"), u) for u in p["website"][:1]] + [("Facebook", u) for u in p["facebook"][:1]] + [("Instagram", u) for u in p["instagram"][:1]]
    if soc:
        ad.append("<p>%s</p>" % " · ".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(n)) for n, u in soc))
    hi = esc(jur) if mother in jur else "%s<br>%s" % (esc(jur), esc(mother))
    return ('<footer class="pf"><div class="pw"><div class="g"><div class="id"><svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="#BFA279" stroke-width="1.3" stroke-linecap="round">%s</g></svg>'
            '<div><p class="nm"><bdi>%s</bdi></p><p class="pl">%s</p><p class="hi">%s</p></div></div><address>%s</address></div><nav aria-label="orthodox.sg">%s</nav>'
            '<p class="d"><a href="%s">orthodox.sg</a> · %s. %s</p></div></footer>') % (
        design.CROSS[motif], esc(p["name"]), esc(place), hi, "".join(ad), nav, esc(portal[0]), esc(portal[1]), esc(T["disclaimer"]))
