#!/usr/bin/env python3
"""Build orthodox.sg/index.html (the portal home page) from:
   - russian-orthodox-church.html  (design, CSS, hero video/photo, reused sections + their translations)
   - portal_i18n.py                 (new portal strings, 20 languages)
   - parishes.csv                   (the parish directory, same columns as the research sheet)
   usage: python3 tools/portal/build_portal.py        (needs node for reading the parish page's dictionaries)
"""
import csv, html, json, re, sys, os, subprocess, tempfile
from urllib.parse import quote
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from portal_i18n import T
from give_i18n import GIVE
from faq_i18n import FAQ, FAQ_ITEMS
for _l in T:
    T[_l]["pGiveTxt"] = GIVE[_l][1]
    T[_l].update(FAQ[_l])

REPO = os.path.dirname(os.path.dirname(HERE))
CSV = os.path.join(HERE, "parishes.csv")
SRC = open(os.path.join(REPO, "russian-orthodox-church.html"), encoding="utf-8").read()
_b = SRC[SRC.find("<body"):]
_s = _b.find("<script>", _b.find("</footer>"))
JS = _b[_s + 8:_b.find("</script>", _s)]                                  # the parish page's main script
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as _f:
    _f.write(JS[:JS.index("/* ---- parish-life slideshow")] + "\nconsole.log(JSON.stringify(I18N));")
I18N = json.loads(subprocess.run(["node", _f.name], capture_output=True, text=True, check=True).stdout)
os.unlink(_f.name)
LANGS = ["en","ru","zh","zh-hant","ms","ta","ml","hi","id","vi","th","my","km","lo","ko","ja","tl","es","pt","fr","de","el","ar","ro"]

# ---------------------------------------------------------------- Stripe payment links (SOMIN PTE LTD, live)
PAY = {
 "once":    {"10": "https://donate.stripe.com/dRmaEY2u8ftk6y89RW9bO2x", "50": "https://donate.stripe.com/7sY00k7Os4OGcWw1lq9bO2y",
             "100": "https://donate.stripe.com/3cIbJ20m0ftkaOofcg9bO2z", "250": "https://donate.stripe.com/eVq00kb0Ea90e0AaW09bO2A",
             "other": "https://donate.stripe.com/bJe9AUgkYftk8Gg9RW9bO2B"},
 "monthly": {"10": "https://buy.stripe.com/eVq8wQc4I3KCbSs8NS9bO2C", "50": "https://buy.stripe.com/3cIaEYc4Ich809K7JO9bO2D",
             "100": "https://buy.stripe.com/5kQ14ob0E0yq5u4e8c9bO2E", "250": "https://buy.stripe.com/aFacN67Os94W1dO0hm9bO2F"},
}

# ---------------------------------------------------------------- parish data
MC = {"Russian (Moscow Patriarchate)": "ru", "Greek (Ecumenical Patriarchate, Constantinople)": "gr",
      "Antiochian (Patriarchate of Antioch – Syria/Lebanon)": "ant", "Russian (ROCOR – Russian Church Abroad)": "rocor",
      "Armenian (Armenian Apostolic Church)": "arm", "Coptic (Egypt)": "copt",
      "Indian (Malankara Orthodox Syrian Church)": "ind", "Syriac / Indian (Jacobite Syrian Orthodox)": "syr"}
CNAME = {"SG": "Singapore", "MY": "Malaysia", "ID": "Indonesia", "TH": "Thailand", "KH": "Cambodia", "LA": "Laos",
         "MM": "Myanmar", "VN": "Vietnam", "PH": "Philippines"}
CC = {"Singapore": "SG", "Malaysia": "MY", "Indonesia": "ID", "Thailand": "TH", "Cambodia": "KH", "Laos": "LA",
      "Myanmar": "MM", "Vietnam": "VN", "Philippines": "PH"}


def urls(cell):
    out = []
    for part in (cell or "").split(";"):
        part = part.strip()
        if not part:
            continue
        tok = part.split()[0]
        if "." not in tok:                       # e.g. "Exarchate Telegram channel"
            continue
        if not tok.startswith("http"):
            tok = "https://" + tok
        out.append(tok)
    return out


PAGES = {x["row"]: x["slug"] for x in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "parishes", "parishes.json"), encoding="utf-8"))}
parishes = []
for row_i, r in enumerate(csv.DictReader(open(CSV, encoding="utf-8"))):
    mc = MC.get(r["Mother church (origin)"], "goc" if r["Mother church (origin)"].startswith("Greek Old") else None)
    assert mc, r["Mother church (origin)"]
    p = {"c": CC[r["Country"]], "n": r["Church / parish"], "city": r["City / area"], "mc": mc,
         "j": r["Jurisdiction / diocese"]}
    web = urls(r["Website"])
    if web: p["web"] = web
    for k, col in (("fb", "Facebook"), ("ig", "Instagram"), ("x", "Other social (VK / Telegram)")):
        u = urls(r[col])
        if u: p[k] = u
    # Route button: a Google Maps directions link to the exact Google listing (place),
    # a street address (address) or, where the church is not on Google Maps, its town (town)
    if r["Map precision"] != "none":
        p["dest"] = r["Map destination"]
        if r["Google Place ID"]: p["pid"] = r["Google Place ID"]
        if r["Map precision"] == "town": p["town"] = 1
    s = r["Congregation size (est.)"].strip()
    if s and s != "Not published":
        p["size"] = s
    if row_i == 0: p["pg"] = "russian-orthodox-church.html"
    elif row_i in PAGES: p["pg"] = PAGES[row_i]
    parishes.append(p)

# ---------------------------------------------------------------- pieces of the parish page
head_src = SRC[:SRC.find("<body")]
body_src = SRC[SRC.find("<body"):]


def section(sid):
    m = re.search(r'<section\b[^>]*\bid="%s"[^>]*>.*?</section>' % sid, body_src, re.S)
    return m.group(0)


EN = dict(I18N["en"]); [EN.update({k: v}) for k, v in T["en"].items()]


def english_fallback(markup):
    """Static text of data-k elements -> English (the parish page's static fallback text is Russian)."""
    def rep(m):
        k = m.group(3)
        if k in EN:
            return m.group(1) + html.escape(EN[k], quote=False) + m.group(5)
        return m.group(0)
    return re.sub(r'(<([a-z0-9]+)\b[^>]*\bdata-k="([^"]+)"[^>]*>)([^<]*)(</\2>)', rep, markup)


styles = head_src[head_src.find("<style>"):head_src.rfind("</head>")]
# the portal speaks of no particular feast -> the ordinary GOLD accent (brand guideline), not the parish's patronal blue
styles = styles.replace("--lit-deep:#2E5C8A; --lit-mid:#7C9CC4; --lit-wash:#E1E3E5;", "--lit-deep:#7A5C28; --lit-mid:#BFA279; --lit-wash:#EDE4D7;")
assert "--lit-deep:#7A5C28" in styles
styles = styles.replace("rgba(46,92,138,.22)", "rgba(191,162,121,.14)")
# keep only the two photographs this page uses (hero, depth band)
for v in ("story", "visit", "school"):
    styles, n = re.subn(r'--img-%s:url\("data:image/jpeg;base64,[A-Za-z0-9+/=]+"\);\n?' % v, "", styles)
    assert n == 1, v

bible, depth, sacr, prayers = (english_fallback(section(s)) for s in ("bible", "depth", "sacraments", "prayers"))

# ---------------------------------------------------------------- scripts reused from the parish page
def js_between(start_marker, end_marker):
    a = JS.index(start_marker); b = JS.index(end_marker, a)
    return JS[a:b]


video_js = js_between("(function(){\n  const hero=document.querySelector(\".hero\"), v=document.getElementById(\"heroVideo\")",
                      "/* keys whose values contain HTML markup */")
prayer_js = JS[JS.index("/* ============ SERVICE-TEXT / PRAYER LIBRARY"):]
small_scripts = re.findall(r"<script>\s*(\(function\(\)\{var a=document\.querySelector\('\.top \.nav a\[aria-current.*?)</script>", body_src, re.S)
langparam = re.search(r'<script id="langparam">.*?</script>', body_src, re.S).group(0)
navsel = re.search(r'<script id="navdropjs">.*?</script>', body_src, re.S).group(0)

# ---------------------------------------------------------------- dictionary for this page
markup_keys = set()
PIECES = []  # filled below; keys gathered after assembling body


def esc(s): return html.escape(s, quote=True)


def t(k): return esc(EN[k])


CROSS = ('<svg viewBox="0 0 60 100" aria-hidden="true"><g stroke="#BFA279" stroke-width="5" fill="none"><line x1="30" y1="8" x2="30" y2="92"/>'
         '<line x1="20" y1="20" x2="40" y2="20"/><line x1="9" y1="38" x2="51" y2="38"/><line x1="14" y1="64" x2="46" y2="72"/></g></svg>')

lang_select = re.search(r'<select class="langsel" id="lang".*?</select>', body_src, re.S).group(0)
hero_video = re.search(r'<video class="hero-video".*?</button>', body_src, re.S).group(0)

tiers = [("10", "pT10n", "pT10d"), ("50", "tier2n", "pT50d"), ("100", "tier3n", "pT100d"), ("250", "tier4n", "pT250d")]
tier_html = "".join(
    '<a class="tier" data-amt="%s" href="%s" rel="noopener"><span class="ta">S$%s<span class="pm" data-k="pPerMonth" hidden>%s</span></span>'
    '<span class="tn" data-k="%s">%s</span><span class="td" data-k="%s">%s</span></a>'
    % (a, PAY["once"][a], a, t("pPerMonth"), n, t(n), d, t(d)) for a, n, d in tiers)
tier_html += ('<a class="tier other" data-amt="other" href="%s" rel="noopener"><span class="ta">S$ …</span>'
              '<span class="tn" data-k="donOtherAmt">%s</span><span class="td" data-k="pTOd">%s</span>'
              '<span class="td once" data-k="pOnce" hidden>%s</span></a>' % (PAY["once"]["other"], t("donOtherAmt"), t("pTOd"), t("pOnce")))

# FAQ: visible on the page and, in English, in the FAQPage markup (the two are built from the same strings)
faq_html = "".join('<details class="pfaq"><summary data-k="%s">%s</summary><div>%s</div></details>'
                   % (q, t(q), "".join('<p data-k="%s">%s</p>' % (a, t(a)) for a in ans)) for q, ans in FAQ_ITEMS)

body = f'''<body>

<!-- ============ TOP BAR ============ -->
<header class="top">
  <div class="row">
    <a class="brand" href="#top">{CROSS}<span class="bt"><span class="ru">orthodox.sg</span><span class="en" data-k="pBrandS">{t("pBrandS")}</span></span></a>
    <nav class="nav" aria-label="Site sections"><a href="calendar.html" data-k="navCal">{t("navCal")}</a><a href="fasting.html" data-k="navFast">{t("navFast")}</a><a href="liturgy.html" data-k="navLit">{t("navLit")}</a><a href="blog/index.html" data-k="navBlog">{t("navBlog")}</a><a href="bible.html" data-k="navBible">{t("navBible")}</a><a href="#parishes" data-k="navPar">{t("navPar")}</a><a class="navgive" href="#donate" data-k="pNavGive">{t("pNavGive")}</a></nav>
    <div class="tools"><div class="langwrap">
      <svg class="globe" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 2.5 15 0 18M12 3c-2.5 2.5-2.5 15 0 18"/></svg>
      {lang_select}
      <svg class="chev" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M2 4l4 4 4-4"/></svg>
    </div></div>
  </div>
</header>

<span id="top"></span>

<!-- ============ HERO ============ -->
<div class="hero">
  {hero_video}
  <div class="wrap">
    <svg class="cross" viewBox="0 0 60 100" aria-hidden="true">
      <g stroke="#BFA279" stroke-width="4.5" fill="none">
        <line x1="30" y1="8" x2="30" y2="92"/><line x1="20" y1="20" x2="40" y2="20"/>
        <line x1="9" y1="38" x2="51" y2="38"/><line x1="14" y1="64" x2="46" y2="72"/>
      </g>
    </svg>
    <div class="ru-name" data-k="pHeroK">{t("pHeroK")}</div>
    <h1 data-k="pHeroT">{t("pHeroT")}</h1>
    <p class="sub" data-k="pHeroS">{t("pHeroS")}</p>
    <div class="cta">
      <a class="btn btn-gold" href="liturgy.html" data-k="heroLiturgy">{t("heroLiturgy")}</a>
      <a class="btn btn-gold" href="bible.html" data-k="navBible">{t("navBible")}</a>
      <a class="btn btn-gold" href="#donate" data-k="pNavGive">{t("pNavGive")}</a>
    </div>
    <div class="reflinks">
      <a class="btn btn-ghost" href="calendar.html" data-k="heroCal">{t("heroCal")}</a>
      <a class="btn btn-ghost" href="fasting.html" data-k="heroFast">{t("heroFast")}</a>
      <a class="btn btn-ghost" href="#parishes" data-k="pHeroCta">{t("pHeroCta")}</a>
    </div>
    <p class="quiet" data-k="pHeroQuiet">{t("pHeroQuiet")}</p>
  </div>
</div>

<!-- ============ SUPPORT THE PROJECT (early band) ============ -->
<section class="give" id="give" aria-label="Support the project">
  <div class="wrap">
    <div class="row">
      <p class="txt"><b data-k="pGiveTxt">{t("pGiveTxt")}</b></p>
      <a class="act" href="#donate"><span data-k="pNavGive">{t("pNavGive")}</span>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
      </a>
    </div>
  </div>
</section>

{prayers}

<hr>

{bible}

<hr>

{depth}

<hr>

{sacr}

<hr>

<!-- ============ PARISH DIRECTORY (by country) ============ -->
<section id="parishes">
  <div class="wrap">
    <span class="kicker" data-k="pParK">{t("pParK")}</span>
    <h2 class="big" data-k="pParT">{t("pParT")}</h2>
    <p class="lead muted narrow" data-k="pParL">{t("pParL")}</p>
    <div class="dir-bar">
      <div class="dir-countries" id="dirCountries" role="tablist" aria-label="Country"></div>
      <button type="button" class="dir-loc" id="dirLoc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="10" r="3"/><path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/></svg><span data-k="pParLoc">{t("pParLoc")}</span></button>
    </div>
    <p class="dir-status" id="dirStatus" aria-live="polite"></p>
    <div id="dirList" class="dir-list"></div>
    <p class="small dir-note" data-k="pParNote">{t("pParNote")}</p>
  </div>
</section>

<hr>


<!-- ============ SUPPORT THE PROJECT (Stripe, SOMIN PTE LTD) ============ -->
<section id="donate">
  <div class="wrap narrow">
    <span class="kicker" data-k="pDonK">{t("pDonK")}</span>
    <h2 class="big" data-k="pDonT">{t("pDonT")}</h2>
    <p class="don-thanks" id="donThanks" role="status" hidden></p>
    <div class="donate">
      <p class="muted" data-k="pDonB">{t("pDonB")}</p>
      <div class="tiers-wrap">
        <label class="don-monthly"><input type="checkbox" id="donMonthly"><span data-k="pDonMonthly">{t("pDonMonthly")}</span></label>
        <p class="small don-mnote" id="donMNote" data-k="pDonMonthlyN" hidden>{t("pDonMonthlyN")}</p>
        <div class="tiers" id="donTiers">{tier_html}</div>
        <p class="small" data-k="pDonCmp">{t("pDonCmp")}</p>
        <p class="small" data-k="pDonPay">{t("pDonPay")}</p>
      </div>
      <div class="note-ark don-who"><p data-k="pDonWho">{t("pDonWho")}</p></div>
    </div>
  </div>
</section>

<hr>

<!-- ============ FAQ ============ -->
<section id="faq">
  <div class="wrap narrow">
    <h2 class="big" data-k="pFaqT">{t("pFaqT")}</h2>
    <div class="pfaqs">{faq_html}</div>
  </div>
</section>

<!-- ============ FOOTER ============ -->
<footer>
  <div class="wrap">
    <svg class="cross" viewBox="0 0 60 100" aria-hidden="true">
      <g stroke="#BFA279" stroke-width="5" fill="none">
        <line x1="30" y1="8" x2="30" y2="92"/><line x1="20" y1="20" x2="40" y2="20"/>
        <line x1="9" y1="38" x2="51" y2="38"/><line x1="14" y1="64" x2="46" y2="72"/>
      </g>
    </svg>
    <div class="fru">orthodox.sg</div>
    <div class="fen" data-k="pFootS">{t("pFootS")}</div>
    <p class="fdisc" data-k="pFootD">{t("pFootD")}</p>
  </div>
</footer>
'''

keys = set(re.findall(r'data-k="([^"]+)"', body)) | {"cat_liturgy", "cat_communion", "cat_short", "pTitle", "pParAuto", "pParGeo",
        "pParDef", "pParOut", "pParGeoErr", "pParCount", "pWeb", "pPage", "pSize", "pParIp", "pMap", "pMapLbl", "pMapTown", "trad_e", "trad_o", "pThanksO", "pThanksM"} \
       | {k for k in T["en"] if k.startswith("mc_")}
DICT = {}
for l in LANGS:
    d = {}
    for k in sorted(keys):
        v = T[l].get(k, I18N[l].get(k))
        if v is None:
            v = T["en"].get(k, I18N["en"].get(k))
            print("fallback to English:", l, k)
        d[k] = v
    DICT[l] = d
missing = [(l, k) for l in LANGS for k in T["en"] if k not in T[l]]
assert not missing, missing[:5]

portal_js = r'''
const I18N = __DICT__;
const PARISHES = __PARISHES__;
const PAY = __PAY__;

const HTML_KEYS = new Set([]);
function applyLang(lang){
  const dict = I18N[lang] || I18N.en;
  document.documentElement.lang = lang;
  if(lang==="ar") document.documentElement.setAttribute("dir","rtl"); else document.documentElement.removeAttribute("dir");
  document.querySelectorAll("[data-k]").forEach(el=>{
    const k = el.getAttribute("data-k");
    if(k in dict) el.textContent = dict[k];
  });
  const sel = document.getElementById("lang");
  if(sel && sel.value!==lang) sel.value = lang;
  document.title = dict.pTitle;
  try{ localStorage.setItem("lang", lang);}catch(e){}
  if(window.renderPrayers) window.renderPrayers();
  if(window.renderDirectory) window.renderDirectory();
  if(window.renderThanks) window.renderThanks();
}
(function(){
  const sel = document.getElementById("lang");
  if(sel) sel.addEventListener("change", ()=>{ applyLang(sel.value); if(window.orthodoxSetLang) window.orthodoxSetLang(sel.value); });
})();

/* ============ PARISH DIRECTORY ============ */
(function(){
  const ORDER=["SG","MY","ID","TH","PH","VN","KH","LA","MM"];
  const EN_NAMES={SG:"Singapore",MY:"Malaysia",ID:"Indonesia",TH:"Thailand",PH:"Philippines",VN:"Vietnam",KH:"Cambodia",LA:"Laos",MM:"Myanmar",BN:"Brunei",TL:"Timor-Leste"};
  const GROUPS=["ru","gr","ant","rocor","arm","copt","ind","syr","goc"];
  const ORIENTAL={arm:1,copt:1,ind:1,syr:1};
  /* time zone -> country (no permission prompt) */
  const TZ={"Asia/Singapore":"SG","Asia/Kuala_Lumpur":"MY","Asia/Kuching":"MY","Asia/Jakarta":"ID","Asia/Pontianak":"ID",
    "Asia/Makassar":"ID","Asia/Jayapura":"ID","Asia/Bangkok":"TH","Asia/Phnom_Penh":"KH","Asia/Vientiane":"LA",
    "Asia/Yangon":"MM","Asia/Rangoon":"MM","Asia/Ho_Chi_Minh":"VN","Asia/Saigon":"VN","Asia/Manila":"PH","Asia/Brunei":"BN","Asia/Dili":"TL"};
  /* reference points for "use my location" (nearest wins) */
  const PTS=[["SG",1.35,103.82],["MY",3.14,101.69],["MY",5.98,116.07],["MY",1.55,110.35],["MY",5.41,100.33],
    ["ID",-6.2,106.8],["ID",3.6,98.67],["ID",-8.65,115.22],["ID",-2.53,140.72],["ID",1.47,124.84],["ID",-7.25,112.75],["ID",-5.14,119.42],
    ["TH",13.75,100.5],["TH",18.79,98.98],["TH",7.88,98.39],["KH",11.56,104.92],["KH",13.36,103.86],["LA",17.97,102.6],
    ["MM",16.8,96.15],["MM",21.97,96.08],["VN",21.03,105.85],["VN",10.82,106.63],["VN",16.05,108.2],
    ["PH",14.6,121.0],["PH",7.07,125.6],["PH",10.3,123.9],["BN",4.9,114.94],["TL",-8.56,125.57]];
  const bar=document.getElementById("dirCountries"), list=document.getElementById("dirList"), status=document.getElementById("dirStatus");
  if(!bar||!list) return;
  const counts={}; PARISHES.forEach(p=>counts[p.c]=(counts[p.c]||0)+1);
  let country="SG", why="def";
  function D(){ return I18N[document.documentElement.lang]||I18N.en; }
  function cname(cc){
    let l=document.documentElement.lang; if(l==="tl") l="fil"; if(l==="zh-hant") l="zh-Hant";
    const own=window.OXL&&OXL.region(cc,l); if(own) return own;
    try{ return new Intl.DisplayNames([l],{type:"region"}).of(cc)||EN_NAMES[cc]; }catch(e){ return EN_NAMES[cc]; }
  }
  function host(u){ try{ return new URL(u).hostname.replace(/^www\./,""); }catch(e){ return u; } }
  function link(href,label,cls){ const a=document.createElement("a"); a.href=href; a.textContent=label; if(cls) a.className=cls;
    if(/^https?:/.test(href)){ a.target="_blank"; a.rel="noopener"; } return a; }
  function render(){
    const d=D();
    bar.textContent="";
    ORDER.forEach(cc=>{ const b=document.createElement("button"); b.type="button"; b.setAttribute("role","tab");
      b.setAttribute("aria-selected", cc===country?"true":"false"); b.dataset.c=cc;
      b.innerHTML='<span class="cn"></span><span class="cc"></span>'; b.querySelector(".cn").textContent=cname(cc); b.querySelector(".cc").textContent=counts[cc]||0;
      b.addEventListener("click",()=>{ country=cc; why="pick"; try{localStorage.setItem("portalCountry",cc);}catch(e){} render(); });
      bar.appendChild(b); });
    const msg = why==="tz"? d.pParAuto : why==="ip"? d.pParIp : why==="geo"? d.pParGeo : why==="out"? d.pParOut : why==="geoerr"? d.pParGeoErr : d.pParDef;
    status.textContent = (why==="out"||why==="geoerr")? msg : msg.replace("{c}", cname(country));
    if(why!=="out" && why!=="geoerr") status.textContent += "  " + d.pParCount.replace("{n}", counts[country]||0);
    list.textContent="";
    GROUPS.forEach(g=>{
      const ps=PARISHES.filter(p=>p.c===country && p.mc===g); if(!ps.length) return;
      const grp=document.createElement("div"); grp.className="dir-group"+(g==="goc"?" goc":"");
      const h=document.createElement("h3"); h.textContent=d["mc_"+g]; grp.appendChild(h);
      const tr=document.createElement("div"); tr.className="dir-trad"; tr.textContent=ORIENTAL[g]? d.trad_o : d.trad_e; grp.appendChild(tr);
      const grid=document.createElement("div"); grid.className="dir-grid";
      ps.forEach(p=>{
        const c=document.createElement("article"); c.className="dir-card";
        const n=document.createElement("h4");
        if(p.pg){ const lg=document.documentElement.lang||"en"; const a=document.createElement("a");
          a.href = /\.html$/.test(p.pg) ? p.pg : "parish/"+(lg==="en"?"":lg+"/")+p.pg+".html"; a.textContent=p.n; n.appendChild(a); }
        else n.textContent=p.n;
        c.appendChild(n);
        const city=document.createElement("div"); city.className="dir-city"; city.textContent=p.city; c.appendChild(city);
        const j=document.createElement("div"); j.className="dir-j"; j.textContent=p.j; c.appendChild(j);
        if(p.size){ const s=document.createElement("div"); s.className="dir-size"; s.textContent=d.pSize+": "+p.size; c.appendChild(s); }
        const ls=document.createElement("div"); ls.className="dir-links";
        /* Google Maps route from where the visitor is to the church (or its town) */
        if(p.dest){
          const mp=link("https://www.google.com/maps/dir/?api=1&destination="+encodeURIComponent(p.dest)
            +(p.pid?"&destination_place_id="+encodeURIComponent(p.pid):""), d.pMapLbl, "map");
          if(p.town){ const t=document.createElement("span"); t.className="town"; t.textContent=" · "+d.pMapTown; mp.appendChild(t); }
          mp.title=d.pMap+": "+p.dest; ls.appendChild(mp);
        }
        (p.web||[]).forEach(u=>ls.appendChild(link(u, d.pWeb)));
        (p.fb||[]).forEach(u=>ls.appendChild(link(u,"Facebook")));
        (p.ig||[]).forEach(u=>ls.appendChild(link(u,"Instagram")));
        (p.x||[]).forEach(u=>ls.appendChild(link(u, /vk\.com/.test(u)?"VK":/t\.me/.test(u)?"Telegram":host(u))));
        if(p.pg){ const lg=document.documentElement.lang||"en";
          const pl=link(/\.html$/.test(p.pg) ? p.pg : "parish/"+(lg==="en"?"":lg+"/")+p.pg+".html", d.pPage, "page"); ls.insertBefore(pl, ls.firstChild); }
        if(ls.childNodes.length) c.appendChild(ls);
        grid.appendChild(c);
      });
      grp.appendChild(grid); list.appendChild(grp);
    });
  }
  function choose(cc, reason){
    if(counts[cc]){ country=cc; why=reason; }
    else { country="SG"; why= cc? "out" : "def"; }
  }
  /* starting country: ?country=, then a visitor's own earlier pick, then the time zone, else Singapore */
  let q=null; try{ q=(new URLSearchParams(location.search).get("country")||"").toUpperCase(); }catch(e){}
  let saved=null; try{ saved=localStorage.getItem("portalCountry"); }catch(e){}
  if(q && counts[q]) choose(q,"pick");
  else if(saved && counts[saved]) choose(saved,"pick");
  else { let tz=""; try{ tz=Intl.DateTimeFormat().resolvedOptions().timeZone||""; }catch(e){}
         if(TZ[tz]) choose(TZ[tz],"tz"); else choose(null,"def");
         /* then the visitor's country from their IP address (country.is: free, no key, returns only the country) */
         let ipc=null; try{ ipc=sessionStorage.getItem("ipCountry"); }catch(e){}
         const useIp=cc=>{ if(why==="pick"||why==="geo"||!cc) return; choose(cc.toUpperCase(),"ip"); render(); };
         if(ipc) useIp(ipc);
         else if(window.fetch){
           const ctl=window.AbortController? new AbortController() : null; if(ctl) setTimeout(()=>ctl.abort(),4000);
           fetch("https://api.country.is/",{signal:ctl?ctl.signal:undefined,credentials:"omit",referrerPolicy:"no-referrer"})
             .then(r=>r.ok?r.json():null).then(j=>{ if(j&&j.country){ try{sessionStorage.setItem("ipCountry",j.country);}catch(e){} useIp(j.country); } })
             .catch(()=>{});
         } }
  const locBtn=document.getElementById("dirLoc");
  if(locBtn){
    if(!("geolocation" in navigator)) locBtn.hidden=true;
    locBtn.addEventListener("click",()=>{
      navigator.geolocation.getCurrentPosition(pos=>{
        const la=pos.coords.latitude, lo=pos.coords.longitude; let best=null, bd=1e9;
        PTS.forEach(([cc,a,b])=>{ const dd=(a-la)*(a-la)+((b-lo)*Math.cos(la*Math.PI/180))*((b-lo)*Math.cos(la*Math.PI/180)); if(dd<bd){bd=dd;best=cc;} });
        if(Math.sqrt(bd)>25) choose(null,"def"); else choose(best,"geo");   /* > ~2,500 km from the region */
        try{ if(counts[country]) localStorage.setItem("portalCountry",country);}catch(e){}
        render();
      },()=>{ why="geoerr"; render(); },{timeout:10000,maximumAge:3600000});
    });
  }
  window.renderDirectory=render;
})();

/* ============ SUPPORT THE PROJECT: one-off or monthly Stripe payment links ============ */
(function(){
  const box=document.getElementById("donMonthly"), wrap=document.getElementById("donTiers"), note=document.getElementById("donMNote");
  if(!box||!wrap) return;
  function upd(){
    const m=box.checked;
    wrap.querySelectorAll("a.tier").forEach(a=>{
      const amt=a.dataset.amt;
      if(amt==="other"){ a.classList.toggle("off",m); a.setAttribute("aria-disabled",m?"true":"false");
        a.querySelector(".once").hidden=!m; if(m) a.removeAttribute("href"); else a.href=PAY.once.other; return; }
      a.href = m? PAY.monthly[amt] : PAY.once[amt];
      const pm=a.querySelector(".pm"); if(pm) pm.hidden=!m;
    });
    if(note) note.hidden=!m;
  }
  box.addEventListener("change",upd); upd();
  window.renderThanks=function(){
    let k=null; try{ k=new URLSearchParams(location.search).get("thanks"); }catch(e){}
    const el=document.getElementById("donThanks"); if(!el||!k) return;
    const d=I18N[document.documentElement.lang]||I18N.en;
    el.textContent = k==="monthly"? d.pThanksM : d.pThanksO; el.hidden=false;
  };
})();

let start = "en";
try{ const q = new URLSearchParams(location.search).get("lang"); if(q && I18N[q]) start = q; }catch(e){}
applyLang(start);
'''
portal_js = (portal_js.replace("__DICT__", json.dumps(DICT, ensure_ascii=False, separators=(",", ":")))
             .replace("__PARISHES__", json.dumps(parishes, ensure_ascii=False, separators=(",", ":")))
             .replace("__PAY__", json.dumps(PAY)))

extra_css = '''<style id="portal">
/* ---- parish directory ---- */
.dir-bar{display:flex;flex-wrap:wrap;align-items:flex-start;gap:12px;margin-top:28px}
.dir-countries{display:flex;flex-wrap:wrap;gap:8px;flex:1 1 auto}
.dir-countries button{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:baseline;gap:7px;
  padding:9px 13px;border:1px solid var(--hairline);background:var(--raised);font:500 .88rem/1 var(--sans);color:var(--ink-2)}
.dir-countries button .cc{font-size:.74rem;color:var(--ink-soft);font-variant-numeric:tabular-nums}
.dir-countries button:hover{border-color:var(--gold);color:var(--ink)}
.dir-countries button[aria-selected="true"]{border-color:var(--gold);box-shadow:inset 0 0 0 1px var(--gold);color:var(--ink);background:var(--page)}
.dir-countries button:focus-visible,.dir-loc:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
.dir-loc{all:unset;box-sizing:border-box;cursor:pointer;display:inline-flex;align-items:center;gap:7px;padding:9px 13px;
  font:500 .84rem/1 var(--sans);color:var(--gold-text);border:1px dashed var(--gold)}
.dir-loc svg{width:16px;height:16px}
.dir-status{margin-top:16px;font:400 .9rem/1.5 var(--sans);color:var(--ink-2)}
.dir-group{margin-top:34px}
.dir-group h3{font:500 1.35rem/1.25 var(--serif);color:var(--ink)}
.dir-group .dir-trad{font:500 .7rem/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--ink-soft);margin:8px 0 14px}
.dir-group.goc h3{color:var(--ink-2)}
.dir-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}
.dir-card{background:var(--raised);border:1px solid var(--hairline);padding:16px 18px 14px}
.dir-card h4{font:600 1.06rem/1.3 var(--serif);color:var(--ink)}
.dir-city{font:500 .86rem/1.4 var(--sans);color:var(--ink-2);margin-top:3px}
.dir-j{font:400 .78rem/1.45 var(--sans);color:var(--ink-soft);margin-top:4px}
.dir-size{font:400 .8rem/1.45 var(--sans);color:var(--ink-2);margin-top:6px}
.dir-links{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:10px}
.dir-links a{font:500 .8rem/1.4 var(--sans);color:var(--gold-text);text-decoration:none;border-bottom:1px solid var(--gold)}
.dir-links a.map{font-weight:600}
.dir-links a.map .town{font-weight:400;color:var(--ink-2)}
.dir-links a.map::before{content:"";display:inline-block;width:10px;height:13px;margin-inline-end:5px;vertical-align:-1px;
  background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 13'%3E%3Cpath d='M5 0a5 5 0 0 0-5 5c0 3.6 5 8 5 8s5-4.4 5-8a5 5 0 0 0-5-5zm0 7a2 2 0 1 1 0-4 2 2 0 0 1 0 4z'/%3E%3C/svg%3E") center/contain no-repeat;
  mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 13'%3E%3Cpath d='M5 0a5 5 0 0 0-5 5c0 3.6 5 8 5 8s5-4.4 5-8a5 5 0 0 0-5-5zm0 7a2 2 0 1 1 0-4 2 2 0 0 1 0 4z'/%3E%3C/svg%3E") center/contain no-repeat}
.dir-links a:hover{color:var(--ink)}
.dir-note{margin-top:30px}
@media(max-width:700px){.dir-grid{grid-template-columns:1fr}}
/* ---- support the project ---- */
.don-monthly{display:inline-flex;align-items:center;gap:10px;font:500 .95rem/1.3 var(--sans);color:var(--ink);cursor:pointer;
  padding:10px 14px;border:1px solid var(--gold);background:var(--raised)}
.don-monthly input{width:18px;height:18px;accent-color:#7A5C28}
.don-mnote{margin-top:10px}
#donTiers .tier{text-decoration:none}
#donTiers .tier .pm{font:500 .8rem/1 var(--sans);color:var(--ink-2);margin-inline-start:6px}
#donTiers .tier.off{opacity:.45;cursor:not-allowed}
#donTiers .tier .once{color:var(--ink-2);font-weight:500}
.don-thanks{margin:18px 0 0;padding:14px 16px;border:1px solid var(--gold);background:var(--raised);font:500 .95rem/1.5 var(--sans);color:var(--ink)}
.don-who{margin-top:26px}
/* ---- FAQ ---- */
.pfaqs{margin-top:22px;border-top:1px solid var(--hairline)}
.pfaq{border-bottom:1px solid var(--hairline)}
.pfaq summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;gap:18px;padding:17px 0;font:600 1.12rem/1.4 var(--serif);color:var(--ink)}
.pfaq summary::-webkit-details-marker{display:none}
.pfaq summary::after{content:"+";flex:none;font:400 1.3rem/1.2 var(--sans);color:var(--gold-text)}
.pfaq[open] summary::after{content:"\\2013"}
.pfaq summary:focus-visible{outline:2px solid var(--gold);outline-offset:3px}
.pfaq div{padding:0 0 18px}
.pfaq p{font:400 1rem/1.65 var(--sans);color:var(--ink-2)}
.pfaq p+p{margin-top:10px}
</style>
'''

desc = ("A home for Orthodox Christians across Asia: the Divine Liturgy and prayers, the Audio Bible, the church calendar "
        "and fasting, readings on the faith and Orthodox churches in Singapore, Malaysia, Indonesia, Thailand, the Philippines "
        "and the rest of South-East Asia — in twenty languages.")
OG_LOCALES = ["en_SG", "ru_RU", "zh_CN", "zh_TW", "ms_MY", "ta_IN", "ml_IN", "hi_IN", "id_ID", "vi_VN", "th_TH", "my_MM", "km_KH", "lo_LA", "ko_KR", "ja_JP",
              "fil_PH", "es_ES", "pt_PT", "fr_FR", "de_DE", "el_GR", "ar_AR", "ro_RO"]
IMG_ALT = "Candles before the Crucifix and the icons in an Orthodox church; text: orthodox.sg — a home for Orthodox Christians across Asia."
KEYWORDS = ("Orthodox Christianity Asia, Orthodox church Singapore, Orthodox church Malaysia, Orthodox church Indonesia, "
            "Orthodox church Thailand, Orthodox church Philippines, Orthodox church Vietnam, Eastern Orthodox South-East Asia, "
            "Divine Liturgy text, Audio Bible, Orthodox calendar, Orthodox fasting, Russian Orthodox Church, Greek Orthodox Church, "
            "Coptic Orthodox, Armenian Church, Malankara Orthodox, Православие в Азии, православный храм Сингапур")
SITE_DESC = ("Orthodox Christianity in Asia: the Divine Liturgy and prayers, the Audio Bible, the church calendar and "
             "fasting guide, readings on the faith and a directory of Orthodox parishes in South-East Asia, in twenty languages.")
def church(p):
    c = {"@type": ["Church", "PlaceOfWorship"], "name": p["n"],
         "address": {"@type": "PostalAddress", "addressLocality": p["city"], "addressCountry": p["c"]},
         "parentOrganization": {"@type": "Organization", "name": p["j"]}}
    if p.get("pg"): c["url"] = "https://orthodox.sg/" + (p["pg"] if p["pg"].endswith(".html") else "parish/" + p["pg"] + ".html")
    elif p.get("web"): c["url"] = p["web"][0]
    if p.get("pid"):   # only exact Google listings; a town is not the church's map
        c["hasMap"] = ("https://www.google.com/maps/search/?api=1&query=" + quote(p["dest"])
                       + "&query_place_id=" + p["pid"])
    same = (p.get("web", []) if p.get("pg") else p.get("web", [])[1:]) + p.get("fb", []) + p.get("ig", []) + p.get("x", [])
    if same: c["sameAs"] = same
    return c
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "@id": "https://orthodox.sg/#website", "name": "orthodox.sg", "alternateName": "Orthodox Christianity in Asia",
     "url": "https://orthodox.sg/", "description": SITE_DESC, "inLanguage": LANGS, "publisher": {"@id": "https://orthodox.sg/#org"}},
    {"@type": "Organization", "@id": "https://orthodox.sg/#org", "name": "orthodox.sg", "url": "https://orthodox.sg/",
     "logo": "https://orthodox.sg/favicon-512.png",
     "parentOrganization": {"@type": "Organization", "name": "SOMIN PTE LTD", "address": {"@type": "PostalAddress", "addressCountry": "SG"}}},
    {"@type": "WebPage", "@id": "https://orthodox.sg/#webpage", "url": "https://orthodox.sg/", "name": T["en"]["pTitle"],
     "description": SITE_DESC, "isPartOf": {"@id": "https://orthodox.sg/#website"}, "inLanguage": "en",
     "primaryImageOfPage": {"@type": "ImageObject", "url": "https://orthodox.sg/og-portal.jpg", "width": 1200, "height": 630},
     "hasPart": [{"@type": "WebPage", "name": "Text of the Divine Liturgy", "url": "https://orthodox.sg/liturgy.html"},
                 {"@type": "WebPage", "name": "Audio Bible", "url": "https://orthodox.sg/bible.html"},
                 {"@type": "WebPage", "name": "Orthodox church calendar", "url": "https://orthodox.sg/calendar.html"},
                 {"@type": "WebPage", "name": "Orthodox fasting calendar", "url": "https://orthodox.sg/fasting.html"},
                 {"@type": "Blog", "name": "Readings", "url": "https://orthodox.sg/blog/index.html"}]},
    {"@type": "FAQPage", "@id": "https://orthodox.sg/#faq", "url": "https://orthodox.sg/#faq", "inLanguage": "en",
     "isPartOf": {"@id": "https://orthodox.sg/#website"},
     "mainEntity": [{"@type": "Question", "name": EN[q], "acceptedAnswer": {"@type": "Answer", "text": " ".join(EN[a] for a in ans)}}
                    for q, ans in FAQ_ITEMS]},
    {"@type": "ItemList", "@id": "https://orthodox.sg/#parishes", "name": "Orthodox parishes in South-East Asia",
     "numberOfItems": len(parishes),
     "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": church(p)} for i, p in enumerate(parishes)]}]}

head = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-VC6N5GMJK4"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-VC6N5GMJK4');
</script>
<title>{esc(T["en"]["pTitle"])}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(KEYWORDS)}">
<meta name="author" content="orthodox.sg">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#1B1917">
<link rel="canonical" href="https://orthodox.sg/">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="orthodox.sg">
<meta property="og:title" content="{esc(T["en"]["pTitle"])}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="https://orthodox.sg/">
<meta property="og:image" content="https://orthodox.sg/og-portal.jpg">
<meta property="og:image:secure_url" content="https://orthodox.sg/og-portal.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(IMG_ALT)}">
<meta property="og:locale" content="en_SG">
{chr(10).join('<meta property="og:locale:alternate" content="%s">' % l for l in OG_LOCALES[1:])}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(T["en"]["pTitle"])}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="https://orthodox.sg/og-portal.jpg">
<meta name="twitter:image:alt" content="{esc(IMG_ALT)}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{re.search(r'<link href="https://fonts.googleapis.com/css2[^>]*>', head_src).group(0)}
{styles}{extra_css}</head>
'''

out = (head + body + '\n<script src="lang-names.js"></script>\n<script>\n' + portal_js + "\n" + video_js + "\n" + prayer_js + "\n</script>\n"
       + "".join("<script>%s</script>\n" % s for s in small_scripts)
       + langparam + "\n" + navsel + "\n"
       + '<script src="site-enhance.js" defer></script>\n</body>\n</html>\n')
open(os.path.join(REPO, "index.html"), "w", encoding="utf-8").write(out)
print("index.html", len(out), "bytes;", len(parishes), "parishes;", len(keys), "keys")
