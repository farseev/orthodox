#!/usr/bin/env python3
"""Build the orthodox.sg parish pages:  python3 tools/parishes/build_parishes.py

Reads tools/parishes/parishes.json (one record per parish, every fact with a source) and
tools/parishes/i18n/<lang>.json (page wording), and writes parish/<slug>.html (English) and
parish/<lang>/<slug>.html for the other 19 languages. Header, styles and footer come from the
matching blog page, so the parish pages share the site chrome. Every page has the same sections in
the same order; unknown facts show an empty state with a "claim this page" prompt.
Claims and corrections go to WhatsApp with a pre-filled message (no backend).
"""
import html, json, os, re, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design, media, rich

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "tools", "parishes")
SITE = "https://orthodox.sg"
WA = "6591227009"
TEMPLATE = "humility-in-orthodox-christianity.html"
LANGS = ["en", "ru", "zh", "zh-hant", "ms", "ta", "hi", "id", "vi", "th", "ko", "ja", "tl", "es", "pt", "fr", "de", "el", "ar", "ro"]
HREFLANG = {"zh": "zh-Hans", "zh-hant": "zh-Hant", "tl": "fil"}
BABEL = {"zh": "zh_Hans", "zh-hant": "zh_Hant", "tl": "fil"}
ISO = {"Singapore": "SG", "Malaysia": "MY", "Indonesia": "ID", "Thailand": "TH", "Cambodia": "KH", "Laos": "LA",
       "Myanmar": "MM", "Vietnam": "VN", "Philippines": "PH"}
SKIP = {0}  # the Dormition parish has its own hand-made page
DORMITION = "russian-orthodox-church.html"

# Short questions for the FAQ block (structured data for answer engines)
FAQ = {
 "en": ("Where is {name}?", "What time are services at {name}?", "Which church does {name} belong to?"),
 "ru": ("Где находится {name}?", "Когда богослужения в приходе {name}?", "К какой Церкви относится {name}?"),
 "zh": ("{name}在哪里？", "{name}的礼拜时间是什么时候？", "{name}隶属于哪个教会？"),
 "zh-hant": ("{name}在哪裡？", "{name}的禮拜時間是什麼時候？", "{name}隸屬於哪個教會？"),
 "ms": ("Di manakah {name}?", "Bilakah waktu ibadat di {name}?", "{name} di bawah gereja mana?"),
 "ta": ("{name} எங்கே உள்ளது?", "{name} இல் வழிபாட்டு நேரங்கள் என்ன?", "{name} எந்தத் திருச்சபையைச் சேர்ந்தது?"),
 "hi": ("{name} कहाँ है?", "{name} में आराधना कब होती है?", "{name} किस कलीसिया से जुड़ा है?"),
 "id": ("Di mana {name}?", "Kapan jadwal ibadah di {name}?", "{name} berada di bawah gereja mana?"),
 "vi": ("{name} ở đâu?", "Giờ phụng vụ tại {name} là khi nào?", "{name} thuộc giáo hội nào?"),
 "th": ("{name} อยู่ที่ไหน", "{name} มีพิธีกรรมเวลาใด", "{name} สังกัดคริสตจักรใด"),
 "ko": ("{name}은(는) 어디에 있나요?", "{name}의 예배 시간은 언제인가요?", "{name}은(는) 어느 교회 소속인가요?"),
 "ja": ("{name}はどこにありますか？", "{name}の奉神礼は何時ですか？", "{name}はどの教会に属していますか？"),
 "tl": ("Nasaan ang {name}?", "Anong oras ang mga serbisyo sa {name}?", "Saang simbahan kabilang ang {name}?"),
 "es": ("¿Dónde está {name}?", "¿A qué hora son los oficios en {name}?", "¿A qué Iglesia pertenece {name}?"),
 "pt": ("Onde fica {name}?", "A que horas são os ofícios em {name}?", "A que Igreja pertence {name}?"),
 "fr": ("Où se trouve {name} ?", "À quelle heure sont les offices à {name} ?", "De quelle Église relève {name} ?"),
 "de": ("Wo ist {name}?", "Wann sind die Gottesdienste in {name}?", "Zu welcher Kirche gehört {name}?"),
 "el": ("Πού βρίσκεται η {name};", "Τι ώρα είναι οι ακολουθίες στην {name};", "Σε ποια Εκκλησία ανήκει η {name};"),
 "ar": ("أين تقع {name}؟", "ما مواعيد الصلوات في {name}؟", "إلى أي كنيسة تنتمي {name}؟"),
 "ro": ("Unde se află {name}?", "Când sunt slujbele la {name}?", "Cărei Biserici aparține {name}?"),
}
WHEN = {"sun": "wSun", "sat": "wSat", "daily": "wDaily", "sun_feast": "wSunFeast", "eve_sun_feast": "wEveSunFeast", "selected_sun": "wSelectedSun"}
SVC = {"liturgy": "sLiturgy", "matins": "sMatins", "matins_liturgy": "sMatinsLiturgy", "hours_liturgy": "sHoursLiturgy",
       "evening_service": "sEvening", "vespers": "sVespers", "morning_prayer": "sMorningPrayer", "evening_prayer": "sEveningPrayer",
       "qurbana": "sQurbana", "morning_rule": "sMorningRule", "evening_rule": "sEveningRule"}
ROLE = {"rector": "rRector", "priest": "rPriest", "vicar": "rVicar"}
FACT = {"meets_at": "fMeetsAt", "cathedral_of": "fCathedral", "consecrated": "fConsecrated", "oldest_sg": "fOldestSg",
        "monument": "fMonument", "hosts_oo": "fHostsOO", "first_outside_india": "fFirstOutsideIndia", "open_daily": "fOpenDaily",
        "house_church": "fHouseChurch", "founded": "fFounded", "registered": "fRegistered", "oldest_yangon": "fOldestYangon",
        "visiting_clergy": "fVisitingClergy", "consecrated_ep": "fConsecratedEp", "mission": "fMission", "unverified": "fUnverified",
        "coptic_id_since": "fCopticIdSince", "monastery": "fMonastery", "education_centre": "fEducation", "orphanage": "fOrphanage",
        "new_community": "fNewCommunity"}
SCHEMA_DAY = {"sun": ["Sunday"], "sat": ["Saturday"], "daily": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}

try:
    from babel import Locale
except ImportError:
    Locale = None


def esc(s):
    return html.escape(s or "", quote=True)


def fill(t, **kw):
    for k, v in kw.items():
        t = t.replace("{" + k + "}", v)
    return t


def names(lang):
    if not Locale:
        return {}, {}
    try:
        L = Locale.parse(BABEL.get(lang, lang))
        return L.territories, L.languages
    except Exception:
        return {}, {}


def page_url(slug, lang):
    return "%s/parish/%s%s.html" % (SITE, "" if lang == "en" else lang + "/", slug)


def rel_up(lang):
    return "../" if lang == "en" else "../../"


def load_template(lang):
    p = os.path.join(ROOT, "blog", "" if lang == "en" else lang, TEMPLATE)
    s = open(p, encoding="utf-8").read()
    t = {}
    t["htmltag"] = re.search(r"<html[^>]*>", s).group(0)
    head = s[s.index("<head>") + 6:s.index("<title>")]
    t["headtop"] = head
    headpart = s[:s.index("</head>")]
    t["style"] = "\n".join(re.findall(r"<style[^>]*>.*?</style>", headpart, re.S))
    body = s.index("<body")
    hdr_end = s.index("</header>", body) + len("</header>")
    t["header"] = s[body:hdr_end]
    t["footer"] = s[s.index("</main>"):]
    m = re.search(r'<nav class="crumb"[^>]*><a href="[^"]*">([^<]*)</a>', s)
    t["home"] = m.group(1) if m else "Home"
    return t


def chrome(t, lang, slug, p=None, place=""):
    up = rel_up(lang)
    blog = up + "blog/" + ("" if lang == "en" else lang + "/")
    hdr = t["header"]
    hdr = re.sub(r' aria-current="page"', "", hdr)
    if p is not None:  # the parish's own name and cross in the header, not the Dormition wordmark
        motif = design.MOTIF.get(p["mother"], "byz")
        brand = ('<a class="brand pbrand" href="%s.html"><svg viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="#BFA279" stroke-width="1.7" stroke-linecap="round">%s</g></svg>'
                 '<span class="bt"><span class="ru"><bdi>%s</bdi></span><span class="en">%s</span></span></a>') % (slug, design.CROSS[motif], esc(p["name"]), esc(place))
        hdr = re.sub(r'<a class="brand".*?</a>', lambda m: brand, hdr, count=1, flags=re.S)
    hdr = re.sub(r'href="index\.html', 'href="' + blog + 'index.html', hdr)
    opts = []
    for L in LANGS:
        if lang == "en":
            u = ("" if L == "en" else L + "/") + slug + ".html"
        else:
            u = ("../" if L == "en" else "../" + L + "/") + slug + ".html"
        label = re.search(r'<option value="%s"[^>]*>([^<]*)</option>' % re.escape(L), hdr).group(1)
        opts.append('<option value="%s" data-u="%s"%s>%s</option>' % (L, u, " selected" if L == lang else "", label))
    hdr = re.sub(r"(<select class=\"langpick\"[^>]*>).*?(</select>)", lambda m: m.group(1) + "".join(opts) + m.group(2), hdr, flags=re.S)
    ftr = t["footer"]
    ftr = re.sub(r'href="index\.html', 'href="' + blog + 'index.html', ftr)
    ftr = re.sub(r'<p class="d">.*?</p>', "", ftr, flags=re.S)
    ftr = ftr.replace("/\\/blog\\/([a-z]{2}(?:-[a-z]{4})?)(?:\\/|$)/", "/\\/(?:blog|parish)\\/([a-z]{2}(?:-[a-z]{4})?)(?:\\/|$)/")
    ftr = ftr.replace("/\\/blog(?:\\/|$)/.test(path)", "/\\/(?:blog|parish)(?:\\/|$)/.test(path)")
    return hdr, ftr


CSS = """<style id="parishcss">
.ph-head{padding:26px 0 8px}
.ph-head .kicker{font:600 .72rem/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--gold-text)}
.ph-head h1{font:600 clamp(1.8rem,4.6vw,2.5rem)/1.15 var(--serif);margin:10px 0 6px}
.ph-head .where{color:var(--ink-2);font-size:1rem}
.badge{display:inline-flex;align-items:center;gap:8px;margin-top:14px;padding:6px 12px;border:1px solid var(--hairline);background:var(--raised);font:600 .78rem/1.2 var(--sans);color:var(--ink-2)}
.badge i{width:9px;height:9px;border-radius:50%;background:#9A9086;display:inline-block}
.badge.ok{border-color:var(--gold)}.badge.ok i{background:#2E7D4F}
.ph-note{font-size:.88rem;color:var(--ink-2);margin-top:8px}
.ctas{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 6px}
.btn{display:inline-flex;align-items:center;gap:8px;padding:11px 18px;font:600 .9rem/1 var(--sans);text-decoration:none;border:1px solid var(--gold);transition:.15s}
.btn.pri{background:var(--gold-text);color:#FDFBF7;border-color:var(--gold-text)}.btn.pri:hover{background:#5f4719}
.btn.gho{background:var(--raised);color:var(--ink)}.btn.gho:hover{background:#EDE4D7}
.btn svg{width:16px;height:16px;flex:none}
.psec{border-top:1px solid var(--hairline);padding:22px 0 6px}
.psec h2{font:600 1.35rem/1.25 var(--serif);margin-bottom:12px}
.glance{display:grid;grid-template-columns:minmax(120px,34%) 1fr;gap:0;border:1px solid var(--hairline);background:var(--raised)}
.glance dt,.glance dd{padding:10px 14px;border-bottom:1px solid var(--hairline);font-size:.95rem}
.glance dt{color:var(--ink-2);font-weight:500}
.glance dt:nth-last-of-type(1),.glance dd:last-of-type{border-bottom:0}
.glance .muted,.muted{color:var(--ink-soft)}
.maplinks{display:flex;flex-wrap:wrap;gap:12px;margin-top:6px;font-size:.88rem}
.svc{list-style:none;border:1px solid var(--hairline);background:var(--raised)}
.svc li{display:grid;grid-template-columns:minmax(140px,40%) 64px 1fr;gap:10px;padding:10px 14px;border-bottom:1px solid var(--hairline);font-size:.95rem}
.svc li:last-child{border-bottom:0}.svc .t{font-variant-numeric:tabular-nums;font-weight:600}
.clist{list-style:none}.clist li{padding:6px 0;border-bottom:1px dashed var(--hairline)}.clist li:last-child{border-bottom:0}
.clist .r{color:var(--ink-2);font-size:.88rem;display:block}
.edit{display:inline-flex;align-items:center;gap:6px;margin-top:10px;font-size:.86rem;color:var(--gold-text)}
.edit svg{width:14px;height:14px}
.give{position:relative;border:1px solid var(--gold);background:var(--raised);padding:22px;overflow:hidden}
.give .blur{filter:blur(6px);user-select:none;pointer-events:none;opacity:.75}
.give .blur div{height:12px;background:#D8CDBB;margin:10px 0;border-radius:2px}
.give .blur .qr{width:92px;height:92px;background:repeating-linear-gradient(45deg,#CFC3AE 0 6px,#E9E1D3 6px 12px);float:right;margin-left:16px}
.give .over{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;padding:18px;background:rgba(253,251,247,.55)}
.give .over p{font-weight:600;max-width:420px}
.claimbox{border:1px solid var(--gold);background:#F1EADF;padding:20px 22px;margin:22px 0}
.claimbox h2{font:600 1.25rem/1.25 var(--serif);margin-bottom:6px}
.reslinks{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px}
.reslinks a{display:block;border:1px solid var(--hairline);background:var(--raised);padding:14px;text-decoration:none;color:var(--ink)}
.reslinks a:hover{border-color:var(--gold)}
.reslinks b{display:block;font:600 1rem/1.3 var(--serif);color:var(--gold-text);margin-bottom:4px}
.reslinks span{font-size:.86rem;color:var(--ink-2)}
.disc{font-size:.84rem;color:var(--ink-2);margin:18px 0 30px}
.pbrand svg{width:20px!important;height:24px!important}.pbrand .ru{white-space:normal!important;max-width:17em;line-height:1.12}.pbrand .en{white-space:normal}
@media(max-width:760px){.pbrand .bt{display:flex!important}.pbrand .ru{max-width:11em;font-size:.8rem}}@media(max-width:420px){.pbrand .ru{max-width:8.5em;font-size:.74rem}}
main.parish .ph-head .kicker{color:var(--acc-deep)}
main.parish .psec h2::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:var(--acc-mid);margin-inline-end:10px;vertical-align:middle;position:relative;top:-2px}
.phero{margin:18px 0 0;background:var(--raised);padding:12px;border:1px solid var(--gold)}
.phero img{display:block;width:100%;aspect-ratio:16/9;object-fit:cover;background:var(--acc-wash)}
.phero .orn{display:block;width:100%;height:auto}
.phero .orn.band{aspect-ratio:720/200}.phero img+.orn.band{display:none}.phero.noimg img,.phero.noimg figcaption{display:none}.phero.noimg img+.orn.band{display:block}.phero .orn.strip{aspect-ratio:720/30;margin-top:10px}
.phero figcaption{font-size:.78rem;color:var(--ink-2);margin-top:8px}
.phero figcaption a{color:var(--ink-2)}
.phero .add{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;margin-top:10px;font-size:.86rem;color:var(--ink-2)}
.phero .add a{color:var(--acc-deep);font-weight:600}
.lead{font:400 1.18rem/1.55 var(--serif);color:var(--ink);border-inline-start:3px solid var(--acc-mid);background:var(--raised);padding:14px 18px;margin-bottom:14px;max-width:none}
.fbbox{border:1px solid var(--hairline);background:var(--raised);padding:16px;display:flex;flex-direction:column;align-items:flex-start;gap:10px}
.fbbox iframe{border:0;width:100%;max-width:500px;height:560px;display:block}
html,body{overflow-x:clip}
.phx{position:relative;isolation:isolate;overflow:hidden;color:#F4EFE6;background:#14110F;padding:8px 0 64px;border-bottom:4px solid var(--acc-mid)}
.phx>.bg{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover;object-position:center 40%}
.phx::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(18,15,13,.78) 0%,rgba(18,15,13,.62) 42%,rgba(16,13,11,.93) 100%),radial-gradient(130% 100% at 14% 120%,rgba(191,162,121,.24) 0%,rgba(191,162,121,.05) 42%,transparent 68%)}
.phx.nophoto::before{background:radial-gradient(120% 90% at 50% 118%,rgba(191,162,121,.30) 0%,rgba(191,162,121,.10) 34%,transparent 62%),radial-gradient(80% 60% at 50% -10%,color-mix(in srgb,var(--acc-mid) 38%,transparent) 0%,transparent 60%),rgba(27,25,23,.86)}
.phx .bgorn{position:absolute;inset:0;z-index:-2;opacity:.55}.phx .bgorn svg{width:100%;height:100%;display:block}
.phx .in{width:min(100% - 32px,720px);margin-inline:auto}
.phx .crumb,.phx .crumb a{color:#B7ADA0}.phx .crumb{padding-bottom:28px}
.phx .xc{width:40px;height:56px;display:block;margin-bottom:22px}
.phx .kicker{display:block;font:500 .78rem/1.5 var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--gold)}
.phx h1{font:500 clamp(2.1rem,5.4vw,3.4rem)/1.1 var(--serif);color:#F4EFE6;margin:12px 0 10px;max-width:18ch}
.phx .where{font-size:1.12rem;color:#E3DACB}
.phx .badge{background:rgba(24,20,16,.55);border-color:rgba(191,162,121,.55);color:#E3DACB}
.phx .ph-note{color:#B7ADA0}
.phx .btn.pri{background:var(--gold);border-color:var(--gold);color:#231d10}.phx .btn.pri:hover{background:#cbb188}
.phx .btn.gho{background:rgba(24,20,16,.45);color:#F4EFE6;border-color:rgba(191,162,121,.7)}.phx .btn.gho:hover{background:rgba(24,20,16,.75)}
.phx .pcred{position:absolute;inset-inline-end:14px;bottom:10px;max-width:min(560px,90%);font-size:.72rem;line-height:1.4;color:#A89E91;text-align:end}
.phx .pcred a{color:#C9BBA5}
.addph{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;margin-top:14px;padding:12px 16px;border:1px dashed var(--gold);background:var(--raised);font-size:.9rem;color:var(--ink-2)}
.addph a{display:inline-flex;align-items:center;gap:6px;color:var(--acc-deep);font-weight:600}.addph svg{width:15px;height:15px}
.gal{columns:2 220px;column-gap:12px}
.gal figure{break-inside:avoid;margin:0 0 12px;background:var(--raised);padding:8px;border:1px solid var(--gold)}
.gal img{display:block;width:100%;height:auto}
.gal figcaption{font-size:.74rem;color:var(--ink-2);margin-top:6px}.gal figcaption a{color:var(--ink-2)}
.vid{position:relative;aspect-ratio:16/9;background:#14110F center/cover no-repeat;border:1px solid var(--gold)}
.vid::before{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(18,15,13,.15),rgba(18,15,13,.55))}
.vid button{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;width:100%;background:none;border:0;color:#F4EFE6;font:600 .95rem/1 var(--sans);cursor:pointer}
.vid button svg{width:64px;height:64px;padding:16px;border:1px solid var(--gold);background:rgba(24,20,16,.6)}
.vid button:hover svg{background:rgba(24,20,16,.85)}
.vid iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.pband{position:relative;isolation:isolate;overflow:hidden;margin:26px calc(50% - 50vw) 0;padding:44px max(16px,calc(50vw - 360px)) 40px;background:#14110F;border-top:0;color:#F4EFE6}
.pband>.bg{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover}
.pband::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(17,15,13,.86),rgba(17,15,13,.76) 45%,rgba(17,15,13,.9))}
.pband h2{color:#F4EFE6}.pband h2::before{background:var(--gold)!important}
.pband .reslinks a{background:rgba(24,20,16,.6);border-color:rgba(191,162,121,.45);color:#F4EFE6;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
.pband .reslinks a:hover{border-color:var(--gold)}.pband .reslinks b{color:var(--gold)}.pband .reslinks span{color:#D8CEC1}
@media(max-width:560px){.phx{padding-bottom:70px}.phx .ctas .btn{width:100%;justify-content:center}.phx .pcred{inset-inline-start:14px;text-align:start}}
@media(max-width:560px){.glance{grid-template-columns:1fr}.glance dt{border-bottom:0;padding-bottom:0}.svc li{grid-template-columns:64px 1fr}.svc li .w{grid-column:1/-1;color:var(--ink-2);font-size:.86rem}}
</style>"""

FBJS = ("<script>document.addEventListener('click',function(e){var y=e.target.closest&&e.target.closest('[data-yt]');if(y){var v=document.createElement('iframe');"
        "v.src='https://www.youtube-nocookie.com/embed/'+y.getAttribute('data-yt')+'?autoplay=1&rel=0';v.title=y.getAttribute('aria-label');v.setAttribute('allow','autoplay; encrypted-media; picture-in-picture');v.setAttribute('allowfullscreen','');"
        "var w=y.parentNode;w.innerHTML='';w.appendChild(v);return}var b=e.target.closest&&e.target.closest('[data-fb]');if(!b)return;"
        "var f=document.createElement('iframe');f.src='https://www.facebook.com/plugins/page.php?href='+encodeURIComponent(b.getAttribute('data-fb'))"
        "+'&tabs=timeline&width=500&height=560&small_header=true&adapt_container_width=true&hide_cover=false&show_facepile=false';"
        "f.title=b.getAttribute('data-t');f.loading='lazy';f.setAttribute('allow','encrypted-media');b.parentNode.replaceChild(f,b)});</script>")
ICON_WA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 18l1.1-3.3A7.5 7.5 0 1 1 10 17.6L6 18Z"/><path d="M9 10.5c0 3 2.5 5.5 5.5 5.5"/></svg>'
ICON_EDIT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4Z"/></svg>'


def abs_url(u, up):
    return SITE + "/" + u[len(up):] if u.startswith(up) else u


def own_figure(p, f):
    return ('<figure><img src="%s" width="%d" height="%d" alt="%s" loading="lazy" decoding="async"><figcaption><a href="%s" target="_blank" rel="noopener">%s</a></figcaption></figure>' % (
        esc(f["src"]), f["w"], f["h"], esc(p["name"]), esc(f["page"]), esc(f["author"])))


def walk_credit(p, T, ownp, photos):
    """photographers and licences of the stills in the video (the loop is shared under the same licence)"""
    fs = ownp[:1] or [photos[i - 1] for i in rich.WALKS[p["slug"]]]
    seen = []
    for f in fs:
        c = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(f["page"]), esc(f["author"]))
        if f["lic"]:
            c += ', <a href="%s" target="_blank" rel="noopener license">%s</a>' % (esc(f["licurl"]), esc(f["lic"]))
        if (f["author"], f["lic"]) not in [x[0] for x in seen]:
            seen.append(((f["author"], f["lic"]), c))
    return "%s: %s" % (esc(T["credPhoto"]), "; ".join(c for _, c in seen))


def domain(u):
    return re.sub(r"^https?://(www\.)?", "", u).rstrip("/")


def rich_hero(p, T, lang, bg, bgimg, up, tmpl, dir_href, country, xcross, mother, place, badge, claimed, dirs, wa_claim, wa_fix, videos, walk, pcred):
    """same hero content as the other pages, with the visitor's needs first: how to get there, the parish's own site, a look inside"""
    b = ['<a class="btn pri" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(dirs), esc(T["mapBtn"]))]
    if p["website"]:
        b.append('<a class="btn gho" href="%s" target="_blank" rel="noopener">%s: %s</a>' % (esc(p["website"][0]), esc(T["lWebsite"]), esc(domain(p["website"][0]))))
    if walk or videos:
        b.append('<a class="btn gho" href="#%s">&#9654; %s</a>' % ("walk" if walk else "video", esc(T["watchBtn"])))
    tools = "" if claimed else '<div class="tools2"><a href="%s" target="_blank" rel="noopener">%s</a><a href="%s" target="_blank" rel="noopener">%s</a></div>' % (
        esc(wa_claim), esc(T["claimBtn"]), esc(wa_fix), esc(T["fixBtn"]))
    return ('<section class="phx rich%s" aria-label="%s">%s%s<div class="in"><nav class="crumb" aria-label="Breadcrumb"><a href="%sindex.html">%s</a> › <a href="%s">%s</a> › %s</nav>'
            '%s<span class="kicker">%s · %s</span><h1><bdi>%s</bdi></h1><p class="where">%s</p><div class="ctas">%s</div>%s%s</div>%s</section>') % (
        "" if bgimg else " nophoto", esc(p["name"]), bg, rich.hero_video(walk, T, lang, esc), up, esc(tmpl["home"]), esc(dir_href), esc(T["crumbDir"]), esc(country),
        xcross, esc(T["kicker"]), esc(mother), esc(p["name"]), esc(place), "".join(b), badge, tools, ('<p class="pcred">%s</p>' % pcred) if pcred else "")


def rich_visit(p, T):
    """service times, address and contacts straight under the hero"""
    if p["services"]:
        sv = "".join('<p>%s <span class="t">%s</span> %s</p>' % (esc(T[WHEN[s["when"]]]), esc(s["time"]), esc(T[SVC[s["svc"]]])) for s in p["services"][:4])
    else:
        sv = '<p class="muted">%s</p>' % esc(T["svcNone"])
    ad = "<p><bdi>%s</bdi></p>" % esc(p["address"]) if p["address"] else '<p class="muted">%s</p>' % esc(T["noFixed"] if p["no_fixed"] else T["noAddress"])
    co = ""
    if p["phone"]:
        co += '<p><a href="tel:%s" dir="ltr">%s</a></p>' % (esc(re.sub(r"[^\d+]", "", p["phone"].split("/")[0])), esc(p["phone"]))
    if p["email"]:
        e = p["email"].split("/")[0].strip()
        co += '<p><a href="mailto:%s" dir="ltr">%s</a></p>' % (esc(e), esc(e))
    co = co or '<p class="muted">%s</p>' % esc(T["contactsNone"])
    return '<div class="visit"><div><b>%s</b>%s</div><div><b>%s</b>%s</div><div><b>%s</b>%s</div></div>' % (esc(T["hServices"]), sv, esc(T["lAddress"]), ad, esc(T["hContacts"]), co)


def rich_find(p, T, lang, dirs, maps, addr):
    """map pinned to the church's own Google listing, with the parish's official pages beside it"""
    src = rich.map_embed(p, lang)
    frame = '<iframe src="%s" title="%s: %s" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>' % (esc(src), esc(T["mapLabel"]), esc(p["name"])) if src else ""
    links = [(T["lWebsite"], u) for u in p["website"]] + [("Facebook", u) for u in p["facebook"]] + [("Instagram", u) for u in p["instagram"]] + [
        ("VK" if "vk.com" in u else T["lOther"], u) for u in p["other"]]
    off = '<ul class="off">%s</ul>' % "".join('<li><a href="%s" target="_blank" rel="noopener">%s<span>%s</span></a></li>' % (
        esc(u), esc(l), esc(domain(u).split("/")[0])) for l, u in links) if links else ""
    ad = "<bdi>%s</bdi>" % esc(p["address"]) if p["address"] else esc(T["noFixed"] if p["no_fixed"] else T["noAddress"])
    return ('<div class="find wide%s">%s<div class="side"><p class="ad">%s</p><div class="ctas"><a class="btn pri" href="%s" target="_blank" rel="noopener">%s</a>'
            '<a class="btn gho" href="%s" target="_blank" rel="noopener">%s</a></div>%s</div></div>') % (
        "" if src else " nomap", frame, ad, esc(dirs), esc(T["mapBtn"]), esc(maps), esc(T["mapOpen"]), off)


def build_page(p, lang, T, tmpl):
    terr, langs = names(lang)
    iso = ISO[p["country"]]
    country = terr.get(iso) or p["country"]
    place = p["city"] + ", " + country if p["city"] and p["city"] != p["country"] else country
    url = page_url(p["slug"], lang)
    up = rel_up(lang)
    wa_claim = "https://wa.me/%s?text=%s" % (WA, quote(fill(T["waClaim"], name=p["name"], url=url)))
    wa_fix = "https://wa.me/%s?text=%s" % (WA, quote(fill(T["waFix"], name=p["name"], url=url)))
    claimed = p["claim"]["status"] == "claimed"
    jur = T["J"][p["jur"]]
    mother = T["M"][p["mother"]]
    trad = T["tradOO"] if p["trad"] == "OO" else T["tradEO"]
    edit = "" if claimed else '<a class="edit" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(wa_claim), ICON_EDIT, esc(T["editCta"]))

    # maps
    q = p["address"] or p["map_dest"] or (p["name"] + ", " + p["city"])
    maps = "https://www.google.com/maps/search/?api=1&query=" + quote(q) + ("&query_place_id=" + quote(p["place_id"]) if p["place_id"] else "")
    dirs = "https://www.google.com/maps/dir/?api=1&destination=" + quote(q) + ("&destination_place_id=" + quote(p["place_id"]) if p["place_id"] else "")
    if p["address"]:
        addr = "<bdi>%s</bdi>" % esc(p["address"])
    elif p["no_fixed"]:
        addr = '<span class="muted">%s</span>' % esc(T["noFixed"])
    else:
        addr = '<span class="muted">%s</span>' % esc(T["noAddress"])
    addr += '<div class="maplinks"><a href="%s" target="_blank" rel="noopener">%s</a><a href="%s" target="_blank" rel="noopener">%s</a></div>' % (
        esc(dirs), esc(T["mapBtn"]), esc(maps), esc(T["mapOpen"]))
    sep = {"ar": "، ", "zh": "、", "zh-hant": "、", "ja": "、"}.get(lang, ", ")
    lnames = sep.join((langs.get(c) or c) for c in p["langs"])
    lnames = lnames[:1].upper() + lnames[1:] if lnames else ""

    glance = [(T["lCountry"], esc(country)), (T["lPlace"], "<bdi>%s</bdi>" % esc(p["area"])), (T["lJur"], esc(jur)), (T["lTrad"], esc(trad)),
              (T["lMother"], esc(mother)), (T["lAddress"], addr),
              (T["lLangs"], esc(lnames) if lnames else '<span class="muted">—</span>')]
    glance_html = '<dl class="glance">' + "".join("<dt>%s</dt><dd>%s</dd>" % (esc(a), b) for a, b in glance) + "</dl>"

    # services
    if p["services"]:
        svc = '<ul class="svc">' + "".join('<li><span class="w">%s</span><span class="t">%s</span><span>%s</span></li>' % (
            esc(T[WHEN[s["when"]]]), esc(s["time"]), esc(T[SVC[s["svc"]]])) for s in p["services"]) + "</ul>"
        svc += '<p class="ph-note">%s%s</p>' % (esc(T["svcCheck"]), (' <a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(p["schedule_url"]), esc(T["svcLink"]))) if p["schedule_url"] else "")
    else:
        svc = '<p class="muted">%s</p>' % esc(T["svcNone"])
        if p["schedule_url"]:
            svc += '<p class="ph-note"><a href="%s" target="_blank" rel="noopener">%s</a></p>' % (esc(p["schedule_url"]), esc(T["svcLink"]))

    # clergy
    if p["clergy"]:
        cl = '<ul class="clist">' + "".join('<li><span class="r">%s</span><bdi>%s</bdi></li>' % (esc(T[ROLE[c["role"]]]), esc(c["name"])) for c in p["clergy"]) + "</ul>"
        cl += '<p class="ph-note">%s</p>' % esc(T["clergyNote"])
    else:
        cl = '<p class="muted">%s</p>' % esc(T["clergyNone"])

    # contacts
    rows = []
    for u in p["website"]:
        rows.append((T["lWebsite"], '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(re.sub(r"^https?://(www\.)?", "", u).rstrip("/")))))
    for u in p["facebook"]:
        rows.append(("Facebook", '<a href="%s" target="_blank" rel="noopener">Facebook</a>' % esc(u)))
    for u in p["instagram"]:
        rows.append(("Instagram", '<a href="%s" target="_blank" rel="noopener">Instagram</a>' % esc(u)))
    for u in p["other"]:
        rows.append((T["lOther"], '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(re.sub(r"^https?://(www\.)?", "", u).split("/")[0]))))
    if p["phone"]:
        tel = re.sub(r"[^\d+]", "", p["phone"].split("/")[0])
        rows.append((T["lPhone"], '<a href="tel:%s" dir="ltr">%s</a>' % (esc(tel), esc(p["phone"]))))
    if p["email"]:
        rows.append((T["lEmail"], " / ".join('<a href="mailto:%s" dir="ltr">%s</a>' % (esc(e.strip()), esc(e.strip())) for e in p["email"].split("/"))))
    ct = ('<dl class="glance">' + "".join("<dt>%s</dt><dd>%s</dd>" % (esc(a), b) for a, b in rows) + "</dl>") if rows else '<p class="muted">%s</p>' % esc(T["contactsNone"])

    # about
    about = [fill(T["aIntro"], name=p["name"], place=place), fill(T["aJur"], jur=jur)]
    for f in p["facts"]:
        about.append(fill(T[FACT[f["k"]]], **f["p"]))
    about_html = "<p>" + " ".join(esc(a) for a in about) + "</p>"

    # bespoke description (page language, else English) and the per-parish look
    dtext, dlang = design.description(p, lang)
    if dtext:
        about_html = '<p class="lead%s"%s>%s</p>' % ("", (' lang="%s"' % HREFLANG.get(dlang, dlang)) if dlang != lang else "", esc(dtext)) + about_html
    colour = design.accent(p["slug"])
    motif = design.MOTIF.get(p["mother"], "byz")
    deep, mid, wash = design.PAL[colour]
    M = media.media(p["slug"])
    photos, region, videos = M["photos"], M["region"], M["videos"]
    R = p["slug"] in rich.SLUGS
    RS = rich.STR[lang]
    ownp = rich.own(p["slug"], up) if R else []
    if ownp:
        photos, region = ownp + photos, None
    walk = rich.walk(p["slug"], up, bool(ownp)) if R else None
    ph = photos[0] if photos else None
    bgimg = ph or region
    fbs = design.fb_pages(p)
    fb_html = "".join('<div class="fbbox"><p class="ph-note">%s</p><button class="btn gho" type="button" data-fb="%s" data-t="%s">%s</button></div>' % (
        esc(T["fbNote"]), esc(u), esc(p["name"]), esc(T["fbBtn"])) for u in fbs[:1])

    # give
    give = ('<div class="give"><div class="blur" aria-hidden="true"><span class="qr"></span><div style="width:70%%"></div><div style="width:55%%"></div>'
            '<div style="width:62%%"></div><div style="width:40%%"></div></div><div class="over"><p>%s</p><a class="btn pri" href="%s" target="_blank" rel="noopener">%s%s</a></div></div>'
            '<p class="ph-note">%s</p>') % (esc(T["giveLocked"]), esc(wa_claim), ICON_WA, esc(T["claimBtn"]), esc(T["giveNote"]))

    blog = up + "blog/" + ("" if lang == "en" else lang + "/")
    res = [(up + "bible.html", T["lkBible"], T["lkBibleD"]), (up + "calendar.html", T["lkCal"], T["lkCalD"]),
           (up + "liturgy.html", T["lkLit"], T["lkLitD"]), (up + "fasting.html", T["lkFast"], T["lkFastD"]),
           (blog + "index.html", T["lkBlog"], T["lkBlogD"])]
    res_html = '<div class="reslinks">' + "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (esc(h), esc(a), esc(b)) for h, a, b in res) + "</div>"

    badge = ('<span class="badge ok"><i></i>%s</span>' % esc(T["badgeClaimed"])) if claimed else (
        '<span class="badge"><i></i>%s</span><p class="ph-note">%s</p>' % (esc(T["badgeUnclaimed"]), esc(T["unclaimedNote"])))
    ctas = "" if claimed else '<div class="ctas"><a class="btn pri" href="%s" target="_blank" rel="noopener">%s%s</a><a class="btn gho" href="%s" target="_blank" rel="noopener">%s</a></div>' % (
        esc(wa_claim), ICON_WA, esc(T["claimBtn"]), esc(wa_fix), esc(T["fixBtn"]))
    claimbox = "" if claimed else '<div class="claimbox"><h2>%s</h2><p>%s</p><div class="ctas"><a class="btn pri" href="%s" target="_blank" rel="noopener">%s%s</a><a class="btn gho" href="%s" target="_blank" rel="noopener">%s</a></div></div>' % (
        esc(T["claimBoxH"]), esc(T["claimBoxP"]), esc(wa_claim), ICON_WA, esc(T["claimBtn"]), esc(wa_fix), esc(T["fixBtn"]))

    def sec(id_, h, body, editable=True):
        return '<section class="psec" id="%s"><h2>%s</h2>%s%s</section>' % (id_, esc(h), body, edit if editable else "")

    dir_href = up + "index.html#parishes"
    # full-width shaded hero, as on the Dormition parish page
    xcross = '<svg class="xc" viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="#BFA279" stroke-width="1.3" stroke-linecap="round">%s</g></svg>' % design.CROSS[motif]
    if bgimg:
        bg = '<img class="bg" src="%s" alt="" fetchpriority="high" decoding="async" referrerpolicy="no-referrer"%s onerror="this.remove()">' % (
            esc(bgimg["src"]), (' style="object-position:%s"' % bgimg["pos"]) if bgimg.get("pos") else "")
        if ph and ph.get("own"):
            pcred = '%s: <a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(T["credPhoto"]), esc(ph["page"]), esc(ph["author"]))
        elif ph:
            pcred = '%s: <a href="%s" target="_blank" rel="noopener">%s</a>, <a href="%s" target="_blank" rel="noopener license">%s</a>' % (
                esc(T["credPhoto"]), esc(ph["page"]), esc(ph["author"]), esc(ph["licurl"]), esc(ph["lic"]))
        else:
            pcred = '<a href="%s" target="_blank" rel="noopener">%s</a> · %s: %s, <a href="%s" target="_blank" rel="noopener license">%s</a>. %s' % (
                esc(region["page"]), esc(region["label"]), esc(T["credPhoto"]), esc(region["author"]), esc(region["licurl"]), esc(region["lic"]), esc(T["regionNote"]))
    else:
        bg = '<div class="bgorn">%s</div>' % design.ornament(p["slug"], motif, colour, 400, strip=True)
        pcred = ""
    hctas = ctas
    if videos:
        vbtn = '<a class="btn gho" href="#video">&#9654; %s</a>' % esc(T["watchBtn"])
        hctas = hctas.replace("</div>", vbtn + "</div>") if hctas else '<div class="ctas">%s</div>' % vbtn
    hero = ('<section class="phx%s" aria-label="%s">%s<div class="in"><nav class="crumb" aria-label="Breadcrumb"><a href="%sindex.html">%s</a> › <a href="%s">%s</a> › %s</nav>'
            '%s<span class="kicker">%s · %s</span><h1><bdi>%s</bdi></h1><p class="where">%s</p>%s%s</div>%s</section>') % (
        "" if bgimg else " nophoto", esc(p["name"]), bg, up, esc(tmpl["home"]), esc(dir_href), esc(T["crumbDir"]), esc(country),
        xcross, esc(T["kicker"]), esc(mother), esc(p["name"]), esc(place), badge, hctas,
        ('<p class="pcred">%s</p>' % pcred) if pcred else "")
    if not ph and not claimed:
        hero += '<div class="addph narrow"><span>%s</span><a href="%s" target="_blank" rel="noopener">%s%s</a></div>' % (esc(T["photoAdd"]), esc(wa_claim), ICON_WA, esc(T["claimBtn"]))
    if R and walk:  # the video's own first frame as the still: hosted here, so the hero never depends on another server
        if not ownp:
            f0 = photos[rich.WALKS[p["slug"]][0] - 1]
            pcred = '%s: <a href="%s" target="_blank" rel="noopener">%s</a>, <a href="%s" target="_blank" rel="noopener license">%s</a>' % (
                esc(T["credPhoto"]), esc(f0["page"]), esc(f0["author"]), esc(f0["licurl"]), esc(f0["lic"]))
        bg = '<img class="bg" src="%s" alt="" fetchpriority="high" decoding="async">' % esc(walk[1])
    if R:
        hero = rich_hero(p, T, lang, bg, bgimg, up, tmpl, dir_href, country, xcross, mother, place, badge, claimed, dirs, wa_claim, wa_fix, videos, walk, pcred)
        hero += rich_visit(p, T)
        if not ph and not claimed:
            hero += '<div class="addph narrow"><span>%s</span><a href="%s" target="_blank" rel="noopener">%s%s</a></div>' % (esc(T["photoAdd"]), esc(wa_claim), ICON_WA, esc(T["claimBtn"]))
    main = '<main class="narrow parish">'
    # gallery: the parish's own freely licensed photos, uncropped, in icon-ark frames
    gal = ""
    if len(photos) > 1:
        gal = '<div class="gal%s">' % ((" wide" + (" two" if len(photos) < 4 else "")) if R else "") + "".join(own_figure(p, f) if f.get("own") else '<figure><a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"></a><figcaption>%s, <a href="%s" target="_blank" rel="noopener license">%s</a></figcaption></figure>' % (
            esc(f["page"]), esc(f["thumb"]), esc(p["name"]), esc(f["author"]), esc(f["licurl"]), esc(f["lic"])) for f in photos[1:]) + "</div>"
    vid = ""
    if videos:
        v = videos[0]
        vid = ('<div class="vid" style="background-image:url(https://i.ytimg.com/vi/%s/hqdefault.jpg)"><button type="button" data-yt="%s" aria-label="%s"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5l11 7-11 7z" fill="currentColor"/></svg><span>%s</span></button></div>'
               '<p class="ph-note">%s — %s · %s</p>') % (esc(v[0]), esc(v[0]), esc(T["videoBtn"]), esc(T["videoBtn"]), "<bdi>%s</bdi>" % esc(v[1]), esc(v[2]), esc(T["videoNote"]))
    # photo band behind the "pray and read" links
    bandimg = (photos[1] if len(photos) > 1 else bgimg)
    band_bg = ('<img class="bg" src="%s" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">' % esc(bandimg["thumb"])) if bandimg else ""
    main += sec("about", T["hAbout"], about_html)
    if walk:
        main += sec("walk", RS[0], '<figure class="walk wide"><video controls muted loop playsinline preload="none" poster="%s" src="%s"></video><figcaption>%s</figcaption></figure>' % (
            esc(walk[1]), esc(walk[0]), esc(RS[2]) + " " + walk_credit(p, T, ownp, photos)), editable=False)
    main += sec("glance", T["hGlance"], glance_html)
    if R:
        main += sec("map", T["mapLabel"], rich_find(p, T, lang, dirs, maps, addr), editable=False)
    main += sec("services", T["hServices"], svc)
    main += sec("clergy", T["hClergy"], cl)
    main += sec("contacts", T["hContacts"], ct)
    if gal:
        main += sec("photos", T["hPhotos"], gal, editable=False)
    if vid:
        main += sec("video", T["hVideo"], vid, editable=False)
    if fb_html:
        main += sec("facebook", T["hFb"], fb_html, editable=False)
    main += sec("give", T["hGive"], give, editable=False)
    main += claimbox
    main += '<section class="psec pband" id="read">%s<h2>%s</h2>%s</section>' % (band_bg, esc(T["hMore"]), res_html)
    # no Sources / credits list at the bottom: every photo carries its author and licence next to it (hero, gallery)
    main += '<p class="disc">%s</p><p><a href="%s">%s %s</a></p></main>' % (esc(T["disclaimer"]), esc(dir_href), "→" if lang == "ar" else "←", esc(T["backDir"]))
    if fb_html or vid:
        main = main.replace("</main>", FBJS + "</main>")
    if walk:
        main = main.replace("</main>", rich.JS + "</main>")
    main = hero + main.replace('<main class="narrow parish">', '<main class="narrow parish">', 1)

    # head
    title = "%s — %s | orthodox.sg" % (p["name"], fill(T["titleTail"], place=place))
    desc = fill(T["metaDesc"], name=p["name"], place=place)
    alts = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (HREFLANG.get(L, L), page_url(p["slug"], L)) for L in LANGS)
    alts += '<link rel="alternate" hreflang="x-default" href="%s">' % page_url(p["slug"], "en")
    sv_text = "; ".join("%s %s %s" % (T[WHEN[s["when"]]], s["time"], T[SVC[s["svc"]]]) for s in p["services"]) or T["svcNone"]
    church = {"@type": "Church", "@id": url + "#church", "name": p["name"], "url": url, "inLanguage": HREFLANG.get(lang, lang),
              "description": (dtext if dtext and dlang == lang else " ".join(about)), "address": {"@type": "PostalAddress", "addressCountry": iso, "addressLocality": p["city"]},
              "hasMap": maps, "isAccessibleForFree": True, "publicAccess": True}
    if p["address"]:
        church["address"]["streetAddress"] = p["address"]
    same = p["website"] + p["facebook"] + p["instagram"] + p["other"]
    if same:
        church["sameAs"] = same
    if ph:
        church["image"] = [abs_url(f["src"], up) for f in photos]
    if p["phone"]:
        church["telephone"] = p["phone"].split("/")[0].strip()
    hours = []
    for s in p["services"]:
        if s["when"] in SCHEMA_DAY:
            hours.append({"@type": "OpeningHoursSpecification", "dayOfWeek": SCHEMA_DAY[s["when"]], "opens": s["time"], "description": T[SVC[s["svc"]]]})
    if hours:
        church["openingHoursSpecification"] = hours
    q1, q2, q3 = [fill(x, name=p["name"]) for x in FAQ[lang]]
    a1 = (p["address"] + ", " + country) if p["address"] else (T["noFixed"] if p["no_fixed"] else T["noAddress"] + " " + place)
    graph = [church,
             {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": HREFLANG.get(lang, lang),
              "about": {"@id": url + "#church"}, "isPartOf": {"@type": "WebSite", "name": "orthodox.sg", "url": SITE + "/"}, "dateModified": p["checked"]},
             {"@type": "BreadcrumbList", "itemListElement": [
                 {"@type": "ListItem", "position": 1, "name": "orthodox.sg", "item": SITE + "/"},
                 {"@type": "ListItem", "position": 2, "name": T["crumbDir"], "item": SITE + "/index.html#parishes"},
                 {"@type": "ListItem", "position": 3, "name": p["name"], "item": url}]},
             {"@type": "FAQPage", "mainEntity": [
                 {"@type": "Question", "name": q1, "acceptedAnswer": {"@type": "Answer", "text": a1}},
                 {"@type": "Question", "name": q2, "acceptedAnswer": {"@type": "Answer", "text": sv_text}},
                 {"@type": "Question", "name": q3, "acceptedAnswer": {"@type": "Answer", "text": jur}}]}]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    head = ("<head>%s<title>%s</title>\n<meta name=\"description\" content=\"%s\">\n<link rel=\"canonical\" href=\"%s\">\n%s\n"
            "<meta property=\"og:type\" content=\"place\"><meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\">"
            "<meta property=\"og:url\" content=\"%s\"><meta property=\"og:site_name\" content=\"orthodox.sg\"><meta name=\"twitter:card\" content=\"summary\">\n"
            "<script type=\"application/ld+json\">%s</script>\n%s\n%s\n</head>\n") % (
        tmpl["headtop"], esc(title), esc(desc), url, alts, esc(title), esc(desc), url, ld, tmpl["style"], CSS + (rich.CSS if R else "") + "<style>:root{--acc-deep:%s;--acc-mid:%s;--acc-wash:%s}</style>" % (deep, mid, wash))
    if ph:
        head = head.replace('<meta name="twitter:card" content="summary">', '<meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">' % esc(abs_url(ph["src"], up)))
    hdr, ftr = chrome(tmpl, lang, p["slug"], p, place)
    return "<!DOCTYPE html>\n" + tmpl["htmltag"] + "\n" + head + hdr + main + ftr


def main():
    data = json.load(open(os.path.join(HERE, "parishes.json"), encoding="utf-8"))
    n = 0
    for lang in LANGS:
        T = json.load(open(os.path.join(HERE, "i18n", lang + ".json"), encoding="utf-8"))
        tmpl = load_template(lang)
        outdir = os.path.join(ROOT, "parish", "" if lang == "en" else lang)
        os.makedirs(outdir, exist_ok=True)
        for p in data:
            if p["row"] in SKIP:
                continue
            open(os.path.join(outdir, p["slug"] + ".html"), "w", encoding="utf-8").write(build_page(p, lang, T, tmpl))
            n += 1
    print("wrote %d parish pages" % n)
    write_sitemap(data)
    write_llms(data)


def write_sitemap(data):
    """parish pages go in their own sitemap (sitemap-parishes.xml), listed in robots.txt"""
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in data:
        if p["row"] in SKIP:
            continue
        alts = "".join('\n    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (HREFLANG.get(L, L), page_url(p["slug"], L)) for L in LANGS)
        alts += '\n    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>' % page_url(p["slug"], "en")
        for L in LANGS:
            out.append("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>%s\n  </url>" % (
                page_url(p["slug"], L), p["checked"], "0.6" if L == "en" else "0.5", alts))
    out.append("</urlset>\n")
    open(os.path.join(ROOT, "sitemap-parishes.xml"), "w", encoding="utf-8").write("\n".join(out))
    rb = os.path.join(ROOT, "robots.txt")
    r = open(rb, encoding="utf-8").read()
    if "sitemap-parishes.xml" not in r:
        open(rb, "w", encoding="utf-8").write(r.rstrip("\n") + "\nSitemap: %s/sitemap-parishes.xml\n" % SITE)


def write_llms(data):
    T = json.load(open(os.path.join(HERE, "i18n", "en.json"), encoding="utf-8"))
    lines = ["## Parish pages", "",
             "One page per Orthodox parish in South-East Asia, in 20 languages (English at /parish/<slug>.html, other languages at "
             "/parish/<lang>/<slug>.html). Pages marked \"Unclaimed\" were compiled by orthodox.sg from public sources and have not "
             "been checked by the parish; donation details are shown only after a parish claims its page.", ""]
    for p in data:
        url = SITE + "/" + (DORMITION if p["row"] in SKIP else "parish/%s.html" % p["slug"])
        lines.append("- [%s, %s](%s): %s" % (p["name"], p["city"], url, T["J"][p["jur"]]))
    block = "\n".join(lines) + "\n"
    lp = os.path.join(ROOT, "llms.txt")
    s = open(lp, encoding="utf-8").read()
    s = re.sub(r"## Parish pages\n.*?(?=\n## |\Z)", "", s, flags=re.S).rstrip("\n") + "\n"
    if "\n## Citation" in s:
        s = s.replace("\n## Citation", "\n" + block + "\n## Citation", 1)
    else:
        s += "\n" + block
    open(lp, "w", encoding="utf-8").write(s)


def preview(mediadir, out):
    """local preview with every church's own photos, cleared or not (English and Russian); nothing here is for publishing"""
    rich.PREVIEW = os.path.abspath(mediadir)
    data = json.load(open(os.path.join(HERE, "parishes.json"), encoding="utf-8"))
    for lang in ("en", "ru"):
        T = json.load(open(os.path.join(HERE, "i18n", lang + ".json"), encoding="utf-8"))
        tmpl = load_template(lang)
        d = os.path.join(out, "parish", "" if lang == "en" else lang)
        os.makedirs(d, exist_ok=True)
        for p in data:
            if p["slug"] not in rich.SLUGS:
                continue
            s = build_page(p, lang, T, tmpl)
            up = rel_up(lang)
            s = re.sub(r'(href|src)="%s(?!parish/media)' % re.escape(up), r'\1="%s/' % SITE, s)
            s = re.sub(r'data-u="(?!(?:\.\./|ru/)?[a-z0-9-]+\.html")(?:\.\./)?', 'data-u="%s/parish/' % SITE, s)
            s = re.sub(r'<script async src="https://www.googletagmanager[^>]*></script>\s*<script>.*?</script>', "", s, count=1, flags=re.S)
            s = s.replace("<title>", '<meta name="robots" content="noindex"><title>', 1)
            open(os.path.join(d, p["slug"] + ".html"), "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--preview":
        preview(sys.argv[2], sys.argv[3])
    else:
        main()
