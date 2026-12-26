"""Per-parish look for the parish pages: liturgical accent from the dedication, header ornament from the
tradition, freely licensed photos (Wikimedia Commons, hot-linked with credit) and the bespoke description.

Accent follows the Russian vestment calendar used across orthodox.sg (Singapore Orthodox identity):
Theotokos -> blue, martyrs and Pascha -> red, monastics and Trinity -> green, the Cross -> purple,
Nativity / Theophany / Transfiguration / Ascension / Christ the Saviour -> white (gesso + gold),
everything else (apostles, hierarchs, archangels, prophets, princes) -> gold.
"""
import hashlib, importlib, os, sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PAL = {  # deep (text / strokes), mid (ornament), wash (band ground)
    "gold": ("#7A5C28", "#BFA279", "#EDE4D7"),
    "blue": ("#2E5C8A", "#7C9CC4", "#E1E3E5"),
    "red": ("#A32B2B", "#C0222A", "#EDCDC9"),
    "green": ("#105C2E", "#4E8A63", "#D9E0D3"),
    "purple": ("#5B2C44", "#8A5A72", "#E3D7D6"),
    "white": ("#7A5C28", "#BFA279", "#FDFBF7"),
}

OVERRIDE = {
    "alabel-blessed-isidore-rostov": "green", "surakarta-meeting-lord": "blue", "bangkok-mark-george-coptic": "red",
    "matina-royal-martyrs-mission-center": "red", "hua-hin-royal-passion-bearers": "red", "cosmas": "red",
    "malang-cosmas-aetolia": "red", "lawigue-mission-seraphim-sarov": "green", "j-p-laurel-vincent-lerins": "green",
    "nias-island-martha": "gold", "pattaya-all-saints": "gold",
}
RULES = [
    ("purple", ["cross"]),
    ("white", ["christ-saviour", "epiphany", "transfiguration", "ascension"]),
    ("blue", ["theotokos", "mother-god", "mary", "annunciation", "dormition", "protection", "kazan", "iveron", "nativity-virgin"]),
    ("red", ["resurrection", "george", "demetrios", "panteleimon", "catherine", "isidore", "ignatius", "paraskeva",
             "eleftherios", "evdokia", "martyr"]),
    ("green", ["trinity", "sergius", "seraphim", "xenia", "matrona", "benedict", "ephraim", "monastery"]),
]


def accent(slug):
    if slug in OVERRIDE:
        return OVERRIDE[slug]
    for colour, keys in RULES:
        if any(k in slug for k in keys):
            return colour
    return "gold"


MOTIF = {"ru": "slav", "rocor": "slav", "ep": "byz", "antioch": "byz", "goc": "byz", "arm": "arm", "copt": "copt",
         "syr": "syr", "mosc": "syr"}

# crosses drawn on a 24-unit grid, stroked
CROSS = {
    "slav": '<path d="M12 2.5V21.5M9 5.5H15M5.5 9.5H18.5M8.2 17.6L15.8 14.6"/>',
    "byz": '<path d="M12 3.5V20.5M3.5 12H20.5"/><path d="M10 3.5H14M10 20.5H14M3.5 10V14M20.5 10V14"/>',
    "arm": ('<path d="M12 5.5V18.5M5.5 12H18.5"/><circle cx="10.6" cy="4.2" r="1.4"/><circle cx="13.4" cy="4.2" r="1.4"/>'
            '<circle cx="10.6" cy="19.8" r="1.4"/><circle cx="13.4" cy="19.8" r="1.4"/><circle cx="4.2" cy="10.6" r="1.4"/>'
            '<circle cx="4.2" cy="13.4" r="1.4"/><circle cx="19.8" cy="10.6" r="1.4"/><circle cx="19.8" cy="13.4" r="1.4"/>'),
    "copt": ('<circle cx="12" cy="12" r="3.6"/><path d="M12 2.5V8.4M12 15.6V21.5M2.5 12H8.4M15.6 12H21.5"/>'
             '<path d="M9.6 2.5H14.4M9.6 21.5H14.4M2.5 9.6V14.4M21.5 9.6V14.4"/>'),
    "syr": ('<path d="M12 5V19M5 12H19"/><circle cx="12" cy="3.4" r="1.3"/><circle cx="10.3" cy="5" r="1.3"/><circle cx="13.7" cy="5" r="1.3"/>'
            '<circle cx="12" cy="20.6" r="1.3"/><circle cx="10.3" cy="19" r="1.3"/><circle cx="13.7" cy="19" r="1.3"/>'
            '<circle cx="3.4" cy="12" r="1.3"/><circle cx="5" cy="10.3" r="1.3"/><circle cx="5" cy="13.7" r="1.3"/>'
            '<circle cx="20.6" cy="12" r="1.3"/><circle cx="19" cy="10.3" r="1.3"/><circle cx="19" cy="13.7" r="1.3"/>'),
}
MEANDER = '<path d="M0 17H5V5H17V13H9V9H13" fill="none"/><path d="M13 9V13H9" fill="none"/>'


def _seed(slug):
    h = hashlib.sha1(slug.encode()).digest()
    return h


def ornament(slug, motif, colour, height=200, strip=False):
    """seeded SVG band: lattice of the tradition's cross on the accent wash, a medallion in the middle"""
    deep, mid, wash = PAL[colour]
    h = _seed(slug)
    tile = 34 + h[0] % 18            # 34..51
    off = h[1] % tile
    op = 0.20 + (h[2] % 10) / 100     # .20 .. .29
    rings = 1 + h[3] % 3
    lattice = h[4] % 2 == 0
    stagger = h[5] % 2 == 0
    pid = "p" + h.hex()[:8]
    sc = tile / 24 * 0.46
    cell = '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (tile / 2 - 12 * sc, tile / 2 - 12 * sc, sc, CROSS[motif])
    cell2 = ""
    if stagger:
        cell2 = '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (-12 * sc, -12 * sc, sc, CROSS[motif])
        cell2 += '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (tile - 12 * sc, tile - 12 * sc, sc, CROSS[motif])
    lines = '<path d="M0 0L%d %dM%d 0L0 %d" stroke-width=".6"/>' % (tile, tile, tile, tile) if lattice else ""
    pat = ('<pattern id="%s" width="%d" height="%d" patternUnits="userSpaceOnUse" x="%d" y="%d">'
           '<g fill="none" stroke="%s" stroke-width="1.5" stroke-linecap="round" opacity="%.2f">%s%s%s</g></pattern>') % (
        pid, tile, tile, off, off // 2, mid, op, lines, cell, cell2)
    W = 720
    body = '<rect width="%d" height="%d" fill="%s"/><rect width="%d" height="%d" fill="url(#%s)"/>' % (W, height, wash, W, height, pid)
    if motif == "byz":
        mid_id = pid + "m"
        pat += ('<pattern id="%s" width="22" height="22" patternUnits="userSpaceOnUse"><g stroke="%s" stroke-width="1.4" opacity=".55">%s</g></pattern>'
                % (mid_id, mid, MEANDER))
        body += '<rect width="%d" height="22" fill="url(#%s)"/><rect y="%d" width="%d" height="22" fill="url(#%s)"/>' % (W, mid_id, height - 22, W, mid_id)
    if not strip:
        cx, cy = W / 2, height / 2
        r = height * 0.33
        med = '<circle cx="%.0f" cy="%.0f" r="%.1f" fill="#FDFBF7" stroke="#BFA279" stroke-width="1"/>' % (cx, cy, r)
        for i in range(1, rings):
            med += '<circle cx="%.0f" cy="%.0f" r="%.1f" fill="none" stroke="#BFA279" stroke-width=".8"/>' % (cx, cy, r + 7 * i)
        big = r * 1.45 / 24
        med += ('<g transform="translate(%.1f %.1f) scale(%.3f)" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round">%s</g>'
                % (cx - 12 * big, cy - 12 * big, big, deep, 1.2 / big * 1.6, CROSS[motif]))
        body += med
    return ('<svg class="orn" viewBox="0 0 %d %d" preserveAspectRatio="xMidYMid slice" role="presentation" aria-hidden="true" focusable="false">'
            '<defs>%s</defs>%s</svg>') % (W, height, pat, body)


# Wikimedia Commons photos, checked 26 Dec 2026. (commons file name, author, licence, licence URL, width)
PHOTOS = {
    "singapore-armenian-apostolic-gregory-illuminator": ("Singapore Armenian-Church-01.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/"),
    "bangkok-nicholas": ("Saint Nicholas Orthodox church in Bangkok (1).jpg", "Radosław Botev", "CC BY 3.0 PL", "https://creativecommons.org/licenses/by/3.0/pl/deed.en"),
    "pattaya-all-saints": ("Храм Всех Святых в Паттайе в 2018 году.jpg", "Andrei Zavialov", "CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/", "50% 30%"),
    "phuket-life-giving-trinity": ("Holy Trinity Church in Phuket.jpg", "Jamie Monk", "CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/"),
    "koh-samui-ascension": ("Фото храма.jpg", "Father Aleksey", "CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/"),
    "chiang-mai-vladimir": ("St. Vladimir Russian Orthodox Church in Chiang Mai.jpg", "Ralph Apeldoorn", "CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"),
    "yangon-armenian-apostolic-john-baptist": ("Armenian Church in Yangon (Myanmar) (28628469950).jpg", "Sasha India", "CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"),
}


def photo(slug):
    if slug not in PHOTOS:
        return None
    f, author, lic, licurl = PHOTOS[slug][:4]
    fn = f.replace(" ", "_")
    return {"src": "https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=1280" % quote(fn),
            "page": "https://commons.wikimedia.org/wiki/File:%s" % quote(fn), "author": author, "lic": lic, "licurl": licurl,
            "pos": PHOTOS[slug][4] if len(PHOTOS[slug]) > 4 else ""}


# Facebook pages that belong to the parish itself (groups cannot be embedded; diocese-wide pages are left out)
FB_SKIP = {"https://www.facebook.com/CopticOrthodoxDioceseOfSydney"}


def fb_pages(p):
    return [u for u in p["facebook"] if "/groups/" not in u and u not in FB_SKIP]


LOCAL = {"Philippines": "tl", "Indonesia": "id", "Thailand": "th", "Malaysia": "ms", "Vietnam": "vi", "Singapore": "zh"}
_D = None


def descriptions():
    global _D
    if _D is None:
        _D = {}
        for m in ("desc_a", "desc_b", "desc_c", "desc_d"):
            _D.update(importlib.import_module(m).D)
    return _D


def description(p, lang):
    """(text, lang of text) for the page language; falls back to English"""
    d = descriptions().get(p["slug"])
    if not d:
        return None, None
    en, ru, loc = d
    if lang == "ru" and ru:
        return ru, "ru"
    local = LOCAL.get(p["country"])
    if loc and lang == local:
        return loc, lang
    tr = _tr(lang if lang != "zh-hant" else "zh").get(p["slug"])
    if lang == "zh-hant":
        src = loc if (loc and local == "zh") else tr
        if src:
            from opencc import OpenCC
            return OpenCC("s2twp").convert(src), "zh-hant"
    elif tr:
        return tr, lang
    return en, "en"


_TR = {}


def _tr(lang):
    """desc_tr/<lang>.json: translations of the English descriptions (slug -> text)"""
    if lang not in _TR:
        import json
        f = os.path.join(HERE, "desc_tr", lang + ".json")
        _TR[lang] = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    return _TR[lang]
