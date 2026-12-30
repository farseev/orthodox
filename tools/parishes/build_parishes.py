#!/usr/bin/env python3
"""Build the orthodox.sg parish pages:  python3 tools/parishes/build_parishes.py

Reads tools/parishes/parishes.json (one record per parish, every fact with a source) and
tools/parishes/i18n/<lang>.json (page wording), and writes parish/<slug>.html (English) and
parish/<lang>/<slug>.html for the other 23 languages. Header, styles and footer come from the
matching blog page, so the parish pages share the site chrome. Every page has the same sections in
the same order; unknown facts show an empty state with a "claim this page" prompt.
Claims and corrections go to WhatsApp with a pre-filled message (no backend).
"""
import html, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import i18n_app
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design, layout, layout_i18n, media, rich

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "tools", "parishes")
SITE = "https://orthodox.sg"
WA = "6591227009"
TEMPLATE = "humility-in-orthodox-christianity.html"
LANGS = ["en", "ru", "zh", "zh-hant", "ms", "ta", "ml", "hi", "id", "vi", "th", "my", "km", "lo", "ko", "ja", "tl", "es", "pt", "fr", "de", "el", "ar", "ro"]
HREFLANG = {"zh": "zh-Hans", "zh-hant": "zh-Hant", "tl": "fil"}
BABEL = {"zh": "zh_Hans", "zh-hant": "zh_Hant", "tl": "fil"}
ISO = {"Singapore": "SG", "Malaysia": "MY", "Indonesia": "ID", "Thailand": "TH", "Cambodia": "KH", "Laos": "LA",
       "Myanmar": "MM", "Vietnam": "VN", "Philippines": "PH"}
SKIP = {0}  # the Dormition parish has its own hand-made page
# web fonts: the Latin / Cyrillic / Greek pair everywhere, plus the page language's own script only
FONT_LINK = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
             '<link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,500;0,600;1,400&amp;family=Inter:wght@400;500;600%s&amp;display=swap" rel="stylesheet">')
FONTS = {l: "&amp;family=Noto+Sans+%s:wght@400;500;600&amp;family=Noto+%s:wght@400;500;600" % (a, b) for l, a, b in (
    ("zh", "SC", "Serif+SC"), ("zh-hant", "TC", "Serif+TC"), ("ja", "JP", "Serif+JP"), ("ko", "KR", "Serif+KR"), ("ta", "Tamil", "Serif+Tamil"),
    ("hi", "Devanagari", "Serif+Devanagari"), ("th", "Thai", "Serif+Thai"), ("ar", "Arabic", "Naskh+Arabic"),
    ("my", "Myanmar", "Serif+Myanmar"), ("km", "Khmer", "Serif+Khmer"), ("lo", "Lao", "Serif+Lao"), ("ml", "Malayalam", "Serif+Malayalam"))}
NEW = layout_i18n.NEW["ui"]   # languages whose Readings are not translated yet: their header and footer come from NEW, their Readings link opens the English ones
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
FAQ.update({l: (u["Q"]["1"], u["Q"]["2"], u["Q"]["3"]) for l, u in NEW.items()})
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


def font_vars(lang):
    m = re.findall(r"family=(Noto\+[A-Za-z+]+):", FONTS.get(lang, ""))
    if not m:
        return ""
    a, b = [x.replace("+", " ") for x in m]
    return ";--sans:'Inter','%s',system-ui,sans-serif;--serif:'EB Garamond','%s',Georgia,serif" % (a, b)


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


def localise_chrome(s, lang, N):
    """header, menu and footer of an English Readings page in a language that has no Readings yet"""
    s = s.replace('<html lang="en"', '<html lang="%s"' % lang, 1)
    for a, b in (("Church calendar", "cal"), ("Fasting", "fast"), ("Divine Liturgy", "lit"), ("Readings", "read"), ("Audio Bible", "bible"),
                 ("Parishes", "par"), ("Support the project", "give"), ("Home", "home")):
        s, k = re.subn(r"(<a [^>]*>)%s(</a>)" % a, lambda m: m.group(1) + esc(N[b]) + m.group(2), s)
        assert k, a
    s = s.replace("Orthodox Christianity in Asia", esc(N["tag"])).replace('aria-label="Site sections"', 'aria-label="%s"' % esc(N["sections"]))
    s = s.replace('class="langpick" aria-label="Language"', 'class="langpick" aria-label="%s"' % esc(N["word"]))
    s = re.sub(r'(<script\b[^>]*\bsrc=")(\.\./[^"]*")', r'\1../\2', s)  # site-enhance.js: the events of every call to action
    return re.sub(r'href="(\.\./[^"]*)"', r'href="../\1"', s)


def load_template(lang):
    p = os.path.join(ROOT, "blog", "" if lang == "en" or lang in NEW else lang, TEMPLATE)
    s = open(p, encoding="utf-8").read()
    if lang in NEW:
        s = localise_chrome(s, lang, NEW[lang]["N"])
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
    t["tagline"] = html.unescape(re.search(r'<div class="fe">([^<]*)</div>', s).group(1))
    return t


def chrome(t, lang, slug, p=None, place=""):
    up = rel_up(lang)
    blog = up + "blog/" + ("" if lang == "en" or lang in NEW else lang + "/")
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
        label = NEW[L]["N"]["label"] if L in NEW else re.search(r'<option value="%s"[^>]*>([^<]*)</option>' % re.escape(L), hdr).group(1)
        opts.append('<option value="%s" data-u="%s"%s>%s</option>' % (L, u, " selected" if L == lang else "", label))
    hdr = re.sub(r"(<select class=\"langpick\"[^>]*>).*?(</select>)", lambda m: m.group(1) + "".join(opts) + m.group(2), hdr, flags=re.S)
    ftr = t["footer"]
    ftr = re.sub(r'href="index\.html', 'href="' + blog + 'index.html', ftr)
    ftr = re.sub(r'<p class="d">.*?</p>', "", ftr, flags=re.S)
    ftr = ftr.replace("/\\/blog\\/([a-z]{2}(?:-[a-z]{4})?)(?:\\/|$)/", "/\\/(?:blog|parish)\\/([a-z]{2}(?:-[a-z]{4})?)(?:\\/|$)/")
    ftr = ftr.replace("/\\/blog(?:\\/|$)/.test(path)", "/\\/(?:blog|parish)(?:\\/|$)/.test(path)")
    ftr = i18n_app.app_only_links(ftr)   # Burmese, Khmer, Lao, Malayalam: links keep the language, except those to the Readings
    return hdr, ftr


ICON_WA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M6 18l1.1-3.3A7.5 7.5 0 1 1 10 17.6L6 18Z"/><path d="M9 10.5c0 3 2.5 5.5 5.5 5.5"/></svg>'
ICON_EDIT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16v4Z"/></svg>'


def abs_url(u, up):
    return SITE + "/" + u[len(up):] if u.startswith(up) else u


def domain(u):
    return re.sub(r"^https?://(www\.)?", "", u).rstrip("/")


def gather(p, T, up):
    """photos of the parish, best first: its own (photos.json), then freely licensed ones from Wikimedia Commons.
    Each: src, thumb, w, h, credit (HTML)."""
    L = layout.local_media(p["slug"])
    base = "%sparish/media/%s/" % (up, p["slug"])
    if L and not layout.cleared(L):
        L = {}
    host = L.get("source", "")
    page = next((u for u in p["website"] if host and host in u), "https://" + host)
    cred = '%s: <a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(T["credPhoto"]), esc(page), esc(host)) if host else ""
    out = []
    for f in L.get("photos", []):
        out.append({"src": base + f["f"], "thumb": base + f["t"], "w": f["w"], "h": f["h"], "cred": cred, "local": True, "pos": f.get("pos", ""), "nohero": f.get("nohero")})
    M = media.media(p["slug"])
    for f in M["photos"]:
        out.append({"src": f["src"], "thumb": f["thumb"], "w": 0, "h": 0, "local": False, "pos": f["pos"],
                    "cred": '%s: <a href="%s" target="_blank" rel="noopener">%s</a>, <a href="%s" target="_blank" rel="noopener license">%s</a>' % (
                        esc(T["credPhoto"]), esc(f["page"]), esc(f["author"]), esc(f["licurl"]), esc(f["lic"]))})
    if L.get("after_commons"):
        out = [f for f in out if not f["local"]] + [f for f in out if f["local"]]
    region = None
    if not out and M["region"]:
        r = M["region"]
        region = {"src": r["src"], "thumb": r["thumb"], "pos": "", "local": False, "cred": '<a href="%s" target="_blank" rel="noopener">%s</a> · %s: %s, <a href="%s" target="_blank" rel="noopener license">%s</a>. %s' % (
            esc(r["page"]), esc(r["label"]), esc(T["credPhoto"]), esc(r["author"]), esc(r["licurl"]), esc(r["lic"]), esc(T["regionNote"]))}
    vids = [{"src": base + v["f"], "poster": base + v["p"], "w": v["w"], "h": v["h"], "bg": v.get("bg"), "loop": v.get("loop")} for v in L.get("videos", [])]
    return out, region, vids, M["videos"], L


def bgimg(f, eager=False):
    if not f:
        return ""
    ref = "" if f["local"] else ' referrerpolicy="no-referrer" onerror="this.remove()"'
    ss = ' srcset="%s 720w, %s 1600w" sizes="100vw"' % (esc(f["thumb"]), esc(f["src"])) if f["local"] else ""
    return '<img class="bg" src="%s"%s alt="" %s decoding="async"%s%s>' % (
        esc(f["src"]), ss, 'fetchpriority="high"' if eager else 'loading="lazy"', (' style="object-position:%s"' % f["pos"]) if f.get("pos") else "", ref)


def build_page(p, lang, T, tmpl):
    S = layout.STR[lang]
    terr, langs = names(lang)
    iso = ISO[p["country"]]
    country = terr.get(iso) or p["country"]
    place = p["city"] + ", " + country if p["city"] and p["city"] != p["country"] else country
    url = page_url(p["slug"], lang)
    up = rel_up(lang)
    wa_claim = "https://wa.me/%s?text=%s" % (WA, quote(fill(T["waClaim"], name=p["name"], url=url)))
    wa_fix = "https://wa.me/%s?text=%s" % (WA, quote(fill(T["waFix"], name=p["name"], url=url)))
    claimed = p["claim"]["status"] == "claimed"
    jur, mother = T["J"][p["jur"]], T["M"][p["mother"]]
    trad = T["tradOO"] if p["trad"] == "OO" else T["tradEO"]
    colour = design.accent(p["slug"])
    motif = design.MOTIF.get(p["mother"], "byz")
    deep, mid, wash = design.PAL[colour]
    ext = ' target="_blank" rel="noopener"'

    # maps
    q = p["address"] or p["map_dest"] or (p["name"] + ", " + p["city"])
    maps = "https://www.google.com/maps/search/?api=1&query=" + quote(q) + ("&query_place_id=" + quote(p["place_id"]) if p["place_id"] else "")
    dirs = "https://www.google.com/maps/dir/?api=1&destination=" + quote(q) + ("&destination_place_id=" + quote(p["place_id"]) if p["place_id"] else "")
    addr = "<bdi>%s</bdi>" % esc(p["address"]) if p["address"] else esc(T["noFixed"] if p["no_fixed"] else T["noAddress"])
    sep = {"ar": "، ", "zh": "、", "zh-hant": "、", "ja": "、"}.get(lang, ", ")
    lnames = sep.join((langs.get(c) or c) for c in p["langs"])
    lnames = lnames[:1].upper() + lnames[1:] if lnames else ""
    tel = re.sub(r"[^\d+]", "", p["phone"].split("/")[0]) if p["phone"] else ""
    mails = [e.strip() for e in (p["email"] or "").split("/") if e.strip()]
    contact = ("tel:" + tel) if tel else ("mailto:" + mails[0]) if mails else (p["facebook"] or p["website"] or p["instagram"] or [""])[0]

    photos, region, vids, yts, L = gather(p, T, up)
    heros = [f for f in photos if not f.get("nohero") and not f["h"] > f["w"]] or photos  # backgrounds: wide photos only
    hero_f = heros[0] if heros else region
    rest = [f for f in heros if f is not hero_f]
    about_f = rest[0] if rest else hero_f if hero_f in photos else None
    band1 = rest[1] if len(rest) > 1 else (about_f or hero_f)
    band2 = rest[2] if len(rest) > 2 else (rest[-1] if rest else hero_f)

    # hero
    walk = rich.walk(p["slug"], up) if not L.get("photos") or L.get("after_commons") else None
    hv = next((v for v in vids if v["bg"]), None)
    loop = (hv["src"], hv["poster"]) if hv else walk
    if len(photos) == 1:
        band1 = band2 = hero_f
    if walk:  # the loop's own first frame is hosted here, so the hero does not depend on another server
        hero_f = {"src": walk[1], "thumb": walk[1], "local": False, "pos": "", "cred": photos[rich.WALKS[p["slug"]][0] - 1]["cred"]}
    bg = bgimg(hero_f, True) if hero_f else '<div class="bgorn">%s</div>' % design.ornament(p["slug"], motif, colour, 400, strip=True)
    video = rich.hero_video(loop, T, lang, esc)
    b = ['<a class="btn pri" href="%s"%s>%s</a>' % (esc(dirs), ext, esc(T["mapBtn"]))]
    if p["website"]:
        b.append('<a class="btn gho" href="%s"%s>%s: <span dir="ltr">%s</span></a>' % (esc(p["website"][0]), ext, esc(T["lWebsite"]), esc(domain(p["website"][0]).split("/")[0])))
    elif p["facebook"]:
        b.append('<a class="btn gho" href="%s"%s>Facebook</a>' % (esc(p["facebook"][0]), ext))
    if len(photos) > 1:
        b.append('<a class="btn gho" href="#photos">%s</a>' % esc(T["hPhotos"]))
    if vids or yts or walk:
        b.append('<a class="btn gho" href="#video">%s</a>' % esc(T["watchBtn"]))
    dir_href = up + "index.html#parishes"
    st = "" if claimed else '<p class="st"><span>%s</span><a href="%s"%s>%s</a></p>' % (esc(T["unclaimedNote"]), esc(wa_fix), ext, esc(T["fixBtn"]))
    hero = ('<section class="phx%s" aria-label="%s">%s%s<div class="pw"><nav class="crumb" aria-label="Breadcrumb"><a href="%sindex.html">%s</a> › <a href="%s">%s</a> › %s</nav>'
            '<svg class="xc" viewBox="0 0 24 24" aria-hidden="true"><g fill="none" stroke="#BFA279" stroke-width="1.3" stroke-linecap="round">%s</g></svg>'
            '<span class="kicker">%s</span><h1><bdi>%s</bdi></h1><p class="where">%s</p><div class="ctas">%s</div>%s</div>%s</section>') % (
        "" if hero_f else " nophoto", esc(p["name"]), bg, video, up, esc(tmpl["home"]), esc(dir_href), esc(T["crumbDir"]), esc(country), design.CROSS[motif],
        esc(mother), esc(p["name"]), esc(place), "".join(b), st, '<p class="pcred">%s</p>' % hero_f["cred"] if hero_f and hero_f["cred"] else "")

    # facts strip
    if p["services"]:
        sv = "".join('<p>%s <span class="t">%s</span> %s</p>' % (esc(T[WHEN[s["when"]]]), esc(s["time"]), esc(T[SVC[s["svc"]]])) for s in p["services"][:4])
    else:
        sv = "<p>%s</p>" % esc(S["askTimes"])
    co = ('<p><a href="tel:%s" dir="ltr">%s</a></p>' % (esc(tel), esc(p["phone"])) if tel else "") + "".join('<p><a href="mailto:%s" dir="ltr">%s</a></p>' % (esc(e), esc(e)) for e in mails[:2])
    if not co:
        co = "".join('<p><a href="%s"%s>%s</a></p>' % (esc(u), ext, n) for n, u in [("Facebook", u) for u in p["facebook"][:1]] + [(esc(domain(u)), u) for u in p["website"][:1]]) or '<p class="muted">%s</p>' % esc(T["contactsNone"])
    visit = '<div class="visit pw"><div><b>%s</b>%s</div><div><b>%s</b><p>%s</p></div><div><b>%s</b>%s</div></div>' % (
        esc(T["hServices"]), sv, esc(T["lAddress"]), addr, esc(T["hContacts"]), co)

    def sec(id_, h, body):
        return '<section class="ps" id="%s"><div class="pw"><h2>%s</h2>%s</div></section>' % (id_, esc(h), body)

    # calendar of services
    cal = layout.calendar(p, T, lang, up, lambda s: T[SVC[s["svc"]]], contact)
    odd = [s for s in p["services"] if s["when"] not in layout.DAYS]
    if odd or not cal:
        if p["services"]:
            cal += '<ul class="svc"%s>' % (' style="margin-top:16px"' if cal else "") + "".join('<li><span class="w">%s</span><span class="t">%s</span><span>%s</span></li>' % (
                esc(T[WHEN[s["when"]]]), esc(s["time"]), esc(T[SVC[s["svc"]]])) for s in (odd if cal else p["services"])) + "</ul>"
        else:
            cal = '<div class="cal"><div class="ft" style="border-top:0"><p>%s</p>%s</div></div>' % (esc(T["svcNone"]), (
                '<a class="btn gho" href="%s"%s>%s</a>' % (esc(p["schedule_url"]), ext, esc(T["svcLink"])) if p["schedule_url"] else
                '<a class="btn gho" href="%s"%s>%s</a>' % (esc(contact), ext if contact.startswith("http") else "", esc(S["askTimes"])) if contact else ""))

    # about
    about = [fill(T["aIntro"], name=p["name"], place=place), fill(T["aJur"], jur=jur)]
    for f in p["facts"]:
        about.append(fill(T[FACT[f["k"]]], **f["p"]))
    dtext, dlang = design.description(p, lang)
    txt = ('<p class="lead"%s>%s</p>' % ((' lang="%s"' % HREFLANG.get(dlang, dlang)) if dlang != lang else "", esc(dtext)) if dtext else "") + "<p>%s</p>" % " ".join(esc(a) for a in about)
    if about_f:
        im = '<figure class="ark"><img class="crop" src="%s" alt="%s" loading="lazy" decoding="async"%s>%s</figure>' % (
            esc(about_f["thumb"]), esc(p["name"]), "" if about_f["local"] else ' referrerpolicy="no-referrer" onerror="this.closest(\'figure\').remove()"', '<figcaption class="cred">%s</figcaption>' % about_f["cred"] if about_f["cred"] else "")
        txt = '<div class="two about"><div>%s</div>%s</div>' % (txt, im)
    else:
        txt = '<div class="about" style="max-width:72ch">%s</div>' % txt

    def band(id_, h, body, f):
        o = bgimg(f) if f else '<div class="bgorn">%s</div>' % design.ornament(p["slug"], motif, colour, 400, strip=True)
        return '<section class="pb%s" id="%s">%s<div class="pw"><h2>%s</h2>%s</div></section>' % ("" if f else " plain", id_, o, esc(h), body)

    glance = [(T["lCountry"], esc(country)), (T["lPlace"], "<bdi>%s</bdi>" % esc(p["area"])), (T["lTrad"], esc(trad)), (T["lMother"], esc(mother)), (T["lJur"], esc(jur)),
              (T["lLangs"], esc(lnames)) if lnames else (T["hClergy"], "; ".join("%s: <bdi>%s</bdi>" % (esc(T[ROLE[c["role"]]]), esc(c["name"])) for c in p["clergy"][:1]) or esc(T["clergyNone"]))]
    glance_html = '<dl class="facts">' + "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(a), v) for a, v in glance) + "</dl>"

    # gallery: every photo of the parish, opened full screen without cropping
    gal = ""
    if len(photos) > 1:
        n = len(photos)
        cells, creds, seen = [], [], set()
        for i, f in enumerate(photos):
            r = f["w"] / f["h"] if f["h"] else 1.4
            cells.append('<button type="button" style="--r:%.2f" data-f="%s"><img src="%s" alt="%s %d" loading="lazy" decoding="async"%s></button>' % (
                r, esc(f["src"]), esc(f["thumb"]), esc(p["name"]), i + 1, "" if f["local"] else ' referrerpolicy="no-referrer" onerror="this.closest(\'button\').remove()"'))
            key = re.sub(r'<a href="[^"]*"', "", f["cred"])  # one line per author and licence
            if key and key not in seen:
                seen.add(key)
                creds.append(f["cred"])
        gal = '<div class="gal%s%s">%s</div>' % (" few" if n < 4 else "", " cut" if n > 12 else "", "".join(cells))
        if n > 12:
            gal += '<div class="ctas"><button class="btn gho" type="button" id="allph">%s</button></div>' % esc(S["more"])
        if creds:
            gal += '<p class="cred">%s</p>' % " · ".join(creds)
        gal += ('<dialog class="lb" aria-label="%s"><img alt=""><button class="x" type="button" aria-label="%s">×</button><button class="pv" type="button" aria-label="%s">‹</button><p aria-live="polite"></p>'
                '<button class="nx" type="button" aria-label="%s">›</button></dialog>') % (esc(T["hPhotos"]), esc(S["close"]), esc(S["prev"]), esc(S["next"]))

    # video: the parish's own files, then YouTube through its own player
    vid = ""
    show = [v for v in vids if not v["loop"]]
    if show:
        vid += '<div class="vids">%s</div>' % "".join('<figure class="ark" style="--r:%.3f"><video controls playsinline preload="none" poster="%s" src="%s"></video></figure>' % (
            v["w"] / v["h"], esc(v["poster"]), esc(v["src"])) for v in show)
    if walk and not yts:  # with a real video on the page, the silent loop stays in the hero only
        vid += '<figure class="ark"><video controls muted loop playsinline preload="none" poster="%s" src="%s" style="display:block;width:100%%;aspect-ratio:16/9"></video><figcaption class="cred">%s %s</figcaption></figure>' % (
            esc(walk[1]), esc(walk[0]), esc(rich.STR[lang][2]), hero_f["cred"])
    for v in yts:
        vid += layout.youtube(v, T, lang, design.ornament(p["slug"], motif, colour, 405, strip=True))

    # visit: map, address, contacts, clergy
    src = rich.map_embed(p, lang)
    frame = '<iframe src="%s" title="%s: %s" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>' % (esc(src), esc(T["mapLabel"]), esc(p["name"])) if src else ""
    rows = [(T["lPhone"], '<a href="tel:%s" dir="ltr">%s</a>' % (esc(tel), esc(p["phone"])))] if tel else []
    rows += [(T["lEmail"], '<a href="mailto:%s" dir="ltr">%s</a>' % (esc(e), esc(e))) for e in mails]
    rows += [(T["lWebsite"], '<a href="%s"%s dir="ltr">%s</a>' % (esc(u), ext, esc(domain(u).split("/")[0]))) for u in p["website"]]
    rows += [(n, '<a href="%s"%s>%s</a>' % (esc(u), ext, n)) for n, us in (("Facebook", p["facebook"]), ("Instagram", p["instagram"])) for u in us]
    rows += [(T["lOther"], '<a href="%s"%s dir="ltr">%s</a>' % (esc(u), ext, esc(domain(u).split("/")[0]))) for u in p["other"]]
    kv = '<ul class="kv">%s</ul>' % "".join("<li><span>%s</span><div>%s</div></li>" % (esc(a), v) for a, v in rows) if rows else '<p class="muted">%s</p>' % esc(T["contactsNone"])
    find = ('<div class="find%s">%s<div class="side"><p class="ad">%s</p><div class="ctas"><a class="btn pri" href="%s"%s>%s</a><a class="btn gho" href="%s"%s>%s</a></div>%s</div></div>') % (
        "" if src else " nomap", frame, addr, esc(dirs), ext, esc(T["mapBtn"]), esc(maps), ext, esc(T["mapOpen"]), kv)
    if p["clergy"]:
        cl = '<ul class="kv">%s</ul>' % "".join("<li><span>%s</span><div><bdi>%s</bdi></div></li>" % (esc(T[ROLE[c["role"]]]), esc(c["name"])) for c in p["clergy"])
    else:
        cl = '<p class="muted">%s</p>' % esc(T["clergyNone"])
    fbs = design.fb_pages(p)
    fb = '<div class="fbbox"><p>%s</p><button class="btn gho" type="button" data-fb="%s" data-t="%s">%s</button></div>' % (esc(T["fbNote"]), esc(fbs[0]), esc(p["name"]), esc(T["fbBtn"])) if fbs else ""
    people = '<section class="ps" id="clergy"><div class="pw%s"><div><h2>%s</h2>%s</div>%s</div></section>' % (
        " two" if fb else "", esc(T["hClergy"]), cl, '<div id="facebook"><h2>%s</h2>%s</div>' % (esc(T["hFb"]), fb) if fb else "")

    # claim: one place on the page, with the giving note
    claim = "" if claimed else ('<section class="ps" id="give"><div class="pw"><div class="two"><div><h2>%s</h2><p>%s</p><p class="note">%s</p></div><div class="claim"><h3>%s</h3><p>%s</p>'
        '<div class="ctas"><a class="btn pri" href="%s"%s>%s%s</a><a class="btn gho" href="%s"%s>%s</a></div></div></div></div></section>') % (
        esc(T["hGive"]), esc(T["giveLocked"]), esc(T["giveNote"]), esc(T["claimBoxH"]), esc(T["claimBoxP"]), esc(wa_claim), ext, ICON_WA, esc(T["claimBtn"]), esc(wa_fix), ext, esc(T["fixBtn"]))

    blog = up + "blog/" + ("" if lang == "en" or lang in NEW else lang + "/")
    res = [(up + "calendar.html", T["lkCal"], T["lkCalD"]), (up + "liturgy.html", T["lkLit"], T["lkLitD"]), (up + "fasting.html", T["lkFast"], T["lkFastD"]),
           (up + "bible.html", T["lkBible"], T["lkBibleD"]), (blog + "index.html", T["lkBlog"], T["lkBlogD"])]
    res_html = '<div class="reslinks">' + "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (esc(h), esc(a), esc(c)) for h, a, c in res) + "</div>"

    main = '<main class="parish">' + visit + sec("services", S["cal"], cal) + sec("about", T["hAbout"], txt) + (sec("video", T["hVideo"], vid) if vid else "") + band("glance", T["hGlance"], glance_html, band1)
    if gal:
        main += sec("photos", T["hPhotos"], gal)
    main += sec("contacts", S["visit"], find) + people + claim + band("read", T["hMore"], res_html, band2) + "</main>" + layout.JS
    main = hero + main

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
    if photos:
        church["image"] = [abs_url(f["src"], up) for f in photos[:12]]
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
    graph += [dict(layout.video_ld(v, p["name"]), about={"@id": url + "#church"}) for v in yts]
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    head = ("<head>%s<title>%s</title>\n<meta name=\"description\" content=\"%s\">\n<link rel=\"canonical\" href=\"%s\">\n%s\n"
            "<meta property=\"og:type\" content=\"place\"><meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\">"
            "<meta property=\"og:url\" content=\"%s\"><meta property=\"og:site_name\" content=\"orthodox.sg\"><meta name=\"twitter:card\" content=\"summary\">\n"
            "<script type=\"application/ld+json\">%s</script>\n%s\n%s\n%s\n</head>\n") % (
        tmpl["headtop"], esc(title), esc(desc), url, alts, esc(title), esc(desc), url, ld, FONTS.get(lang, "") and FONT_LINK % FONTS[lang] or FONT_LINK % "", tmpl["style"], layout.CSS + "<style>:root{--acc-deep:%s;--acc-mid:%s;--acc-wash:%s%s}</style>" % (deep, mid, wash, font_vars(lang)))
    og = "%sparish/media/%s/%s" % (up, p["slug"], L["og"]) if L.get("og") else photos[0]["src"] if photos else ""
    if og:
        head = head.replace('<meta name="twitter:card" content="summary">', '<meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">' % esc(abs_url(og, up)))
    hdr, ftr = chrome(tmpl, lang, p["slug"], p, place)
    ftr = re.sub(r"<footer.*?</footer>", lambda m: layout.footer(p, T, lang, up, place, jur, mother, re.search(r"<nav>(.*?)</nav>", m.group(0), re.S).group(1), (up + "index.html", tmpl["tagline"])), ftr, count=1, flags=re.S)
    return "<!DOCTYPE html>\n" + tmpl["htmltag"] + "\n" + head + hdr + main + ftr


def main():
    data = json.load(open(os.path.join(HERE, "parishes.json"), encoding="utf-8"))
    n = 0
    layout.write_brief(LANGS)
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


UPDATED = "2026-12-27"   # day of the last change to the design or content of all parish pages; bump it with such a change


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
                page_url(p["slug"], L), max(p["checked"], UPDATED), "0.6" if L == "en" else "0.5", alts))
    out.append("</urlset>\n")
    open(os.path.join(ROOT, "sitemap-parishes.xml"), "w", encoding="utf-8").write("\n".join(out))
    rb = os.path.join(ROOT, "robots.txt")
    r = open(rb, encoding="utf-8").read()
    if "sitemap-parishes.xml" not in r:
        open(rb, "w", encoding="utf-8").write(r.rstrip("\n") + "\nSitemap: %s/sitemap-parishes.xml\n" % SITE)


def write_llms(data):
    T = json.load(open(os.path.join(HERE, "i18n", "en.json"), encoding="utf-8"))
    lines = ["## Parish pages", "",
             "One page per Orthodox parish in South-East Asia, in %d languages (English at /parish/<slug>.html, other languages at "
             "/parish/<lang>/<slug>.html). Pages marked \"Unclaimed\" were compiled by orthodox.sg from public sources and have not "
             "been checked by the parish; donation details are shown only after a parish claims its page." % len(LANGS), ""]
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


if __name__ == "__main__":
    main()
