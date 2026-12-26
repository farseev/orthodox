"""Richer look for selected parish pages: moving hero, visit strip, silent walkthrough, framed gallery and exact map.

SLUGS     pages that get the richer look (same sections and order as every other parish page).
WALKS     silent walkthrough loops made from the licensed photos in media.PHOTOS: slug -> 1-based photo numbers used.
          Files: parish/media/<slug>/walk.mp4 + walk.jpg (poster). A loop made from CC BY-SA photos is itself CC BY-SA.
OWN       photos taken from a parish's or diocese's own website. They are shown ONLY when that source is marked
          "cleared": true in permissions.json, i.e. the parish or diocese has agreed in writing. Until then they are not
          copied into this repository; a local preview can be built with  build_parishes.py --preview <media dir> <out dir>.
          Rule for every photo, as elsewhere on the site: no child's face, even in the background.
"""
import base64, json, os, re, struct
from urllib.parse import quote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PREVIEW = None  # media directory when building a local preview

SLUGS = set("""alabel-blessed-isidore-rostov arakan-nativity-theotokos banate-dormition-theotokos bangkok-nicholas cebu-nicholas-wonderworker
chiang-mai-vladimir davao-city-blessed-matrona-moscow east-jakarta-epiphany general-santos-resurrection-christ
hanoi-xenia-petersburg ho-chi-minh-city-protection-mother-god hua-hin-royal-passion-bearers kapehan-john-shanghai
kayupo-nicholas-wonderworker kiamba-john-shanghai kinabalan-thomas-apostle koh-chang-sergius-radonezh koh-phangan-seraphim-sarov
koh-samui-ascension lambayong-ignatius-god-bearer lawigue-mission-seraphim-sarov little-baguio-helena mahongok-archangel-michael
makalangot-seraphim-sarov medan-demetrios nha-trang-nicholas-wonderworker nias-island-martha paranaque-iveron-icon-mother-god
pattaya-protection-mother-god phnom-penh-george-victory-bearer phuket-life-giving-trinity ratchaburi-dormition-monastery
santo-nino-luke sihanoukville-panteleimon singapore-holy-resurrection sumbul-agios-ephraim tagaytay-christ-saviour talas-epiphany
tarutung-aghia-evdokia vientiane-alexander-nevsky vung-tau-kazan-icon-mother-god yangon-transfiguration-lord""".split())
WALKS = {"bangkok-nicholas": [3, 1, 4, 5], "phuket-life-giving-trinity": [1, 2], "ratchaburi-dormition-monastery": [1], "chiang-mai-vladimir": [1]}

STR = {  # hWalk, pause, walkNote
 "en": ("A look around the church", "Pause video", "Silent video made from photographs."),
 "ru": ("Взгляд на храм", "Остановить видео", "Видео без звука, собранное из фотографий."),
 "zh": ("走近教堂", "暂停视频", "由照片制作的无声视频。"),
 "zh-hant": ("走近教堂", "暫停影片", "由照片製作的無聲影片。"),
 "ms": ("Meninjau gereja", "Jeda video", "Video tanpa suara, dibuat daripada foto."),
 "ta": ("ஆலயத்தில் ஒரு பார்வை", "வீடியோவை இடைநிறுத்து", "புகைப்படங்களிலிருந்து உருவாக்கப்பட்ட ஒலியற்ற வீடியோ."),
 "hi": ("गिरजाघर की एक झलक", "वीडियो रोकें", "तस्वीरों से बना मूक वीडियो।"),
 "id": ("Melihat gereja", "Jeda video", "Video tanpa suara yang dibuat dari foto."),
 "vi": ("Một vòng quanh nhà thờ", "Tạm dừng video", "Video không tiếng, dựng từ ảnh chụp."),
 "th": ("ชมโบสถ์", "หยุดวิดีโอชั่วคราว", "วิดีโอไม่มีเสียง จัดทำจากภาพถ่าย"),
 "ko": ("성당 둘러보기", "동영상 일시정지", "사진으로 만든 무음 동영상입니다."),
 "ja": ("聖堂を巡る", "動画を一時停止", "写真から作成した無音の動画です。"),
 "tl": ("Isang sulyap sa simbahan", "I-pause ang video", "Tahimik na video na gawa sa mga larawan."),
 "es": ("Un recorrido por la iglesia", "Pausar vídeo", "Vídeo sin sonido hecho con fotografías."),
 "pt": ("Um olhar pela igreja", "Pausar vídeo", "Vídeo sem som feito com fotografias."),
 "fr": ("Un regard sur l’église", "Mettre la vidéo en pause", "Vidéo muette réalisée à partir de photographies."),
 "de": ("Ein Blick auf die Kirche", "Video pausieren", "Stummes Video aus Fotografien."),
 "el": ("Μια ματιά στον ναό", "Παύση βίντεο", "Βίντεο χωρίς ήχο από φωτογραφίες."),
 "ar": ("جولة في الكنيسة", "إيقاف الفيديو مؤقتًا", "فيديو صامت مُعدّ من صور فوتوغرافية."),
 "ro": ("O privire asupra bisericii", "Pune videoclipul pe pauză", "Videoclip fără sunet, realizat din fotografii."),
}

_perm = None


def permissions():
    global _perm
    if _perm is None:
        _perm = json.load(open(os.path.join(HERE, "permissions.json"), encoding="utf-8"))
    return _perm


def own(slug, up):
    """[photo dicts] from the parish's own site: preview builds show all, the live site only cleared sources"""
    f = os.path.join(PREVIEW, "own.json") if PREVIEW else os.path.join(HERE, "own.json")
    if not os.path.exists(f):
        return []
    out = []
    for m in json.load(open(f, encoding="utf-8")).get(slug, []):
        host = urlsplit(m["page"]).netloc.replace("www.", "")
        src = permissions()["sources"].get(host, {})
        if not (PREVIEW or src.get("cleared")):
            continue
        u = "%sparish/media/%s" % (up, m["file"])
        out.append({"own": True, "src": u, "thumb": u, "page": m["page"], "host": host, "author": src.get("name", host), "w": m["w"], "h": m["h"],
                    "lic": "", "licurl": "", "pos": "", "label": "", "title": m["title"]})
    return out


def walk(slug, up, has_own):
    """(mp4, poster) URLs or None"""
    if has_own or slug in WALKS:
        base = PREVIEW if PREVIEW else os.path.join(ROOT, "parish", "media")
        if os.path.exists(os.path.join(base, slug, "walk.mp4")):
            return "%sparish/media/%s/walk.mp4" % (up, slug), "%sparish/media/%s/walk.jpg" % (up, slug)
    return None


def map_embed(p, lang):
    """Google's keyless embed, pinned to the exact listing: the place ID carries the listing's CID"""
    hl = {"zh": "zh-CN", "zh-hant": "zh-TW", "tl": "fil"}.get(lang, lang)
    if p["place_id"]:
        b = base64.urlsafe_b64decode(p["place_id"] + "=" * (-len(p["place_id"]) % 4))
        if b[:3] == b"\x0a\x12\x09" and b[11] == 0x11:
            return "https://www.google.com/maps?cid=%d&z=16&hl=%s&output=embed" % (struct.unpack("<Q", b[12:20])[0], hl)
    if p["map_precision"] == "address":
        return "https://www.google.com/maps?q=%s&z=16&hl=%s&output=embed" % (quote(p["address"] or p["map_dest"]), hl)
    return None  # only the town is known: no pin that would send someone to the wrong door


CSS = """<style id="richcss">
.rich.phx{display:flex;flex-direction:column;justify-content:flex-end;min-height:min(86vh,820px);padding:8px 0 132px}
.rich.phx .in{width:min(100% - 32px,1080px)}
.rich.phx .crumb{padding-bottom:clamp(40px,14vh,150px)}
.rich.phx::before{background:linear-gradient(180deg,rgba(18,15,13,.66) 0%,rgba(18,15,13,.22) 34%,rgba(16,13,11,.62) 68%,rgba(14,12,10,.95) 100%),linear-gradient(90deg,rgba(16,13,11,.55) 0%,rgba(16,13,11,.12) 62%,transparent 100%)}
.rich.phx h1{font-size:clamp(2.35rem,6.2vw,4.5rem);line-height:1.04;max-width:16ch;text-wrap:balance}
.rich.phx .where{font-size:1.2rem}
.rich .hv{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover;opacity:0;transition:opacity 1.4s}
.rich .hv.on{opacity:1}
.rich .hvb{position:absolute;inset-inline-end:16px;top:16px;width:44px;height:44px;display:none;align-items:center;justify-content:center;background:rgba(24,20,16,.6);border:1px solid rgba(191,162,121,.7);color:#F4EFE6;cursor:pointer}
.rich .hvb.on{display:flex}.rich .hvb svg{width:18px;height:18px}
.rich .hvb .pl,.rich .hvb.off .pa{display:none}.rich .hvb.off .pl{display:block}
.rich .tools2{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:16px;font-size:.86rem;align-items:center}
.rich .tools2 a{color:#D8CEC1;text-underline-offset:3px;padding:5px 0}.rich .tools2 a:hover{color:var(--gold)}
.rich.phx .pcred{bottom:88px}
@media(min-width:768px) and (prefers-reduced-motion:no-preference){.rich.phx>.bg{animation:drift 38s ease-in-out infinite alternate}
@keyframes drift{from{transform:scale(1.02)}to{transform:scale(1.11) translate3d(-1.2%,-1.4%,0)}}}
.visit{position:relative;z-index:2;width:min(100% - 32px,1080px);margin:-76px auto 0;display:grid;grid-template-columns:repeat(3,1fr);background:var(--raised);border:1px solid var(--gold)}
.visit>div{padding:22px 24px;min-width:0}.visit>div+div{border-inline-start:1px solid var(--hairline)}
.visit b{display:block;font:600 .82rem/1.3 var(--sans);color:var(--acc-deep);margin-bottom:7px}
.visit p{font-size:.95rem;line-height:1.55;overflow-wrap:anywhere}.visit p+p{margin-top:4px}
.visit .t{font-weight:600;font-variant-numeric:tabular-nums}
.wide{width:min(100vw - 32px,1080px);margin-inline:calc(50% - min(50vw - 16px,540px))}
main.parish .psec{padding:38px 0 14px}
main.parish .psec h2{font-size:clamp(1.5rem,3vw,1.95rem);font-weight:500}
.walk{background:var(--raised);border:1px solid var(--gold);padding:14px}
.walk video{display:block;width:100%;aspect-ratio:16/9;background:#14110F;object-fit:cover}
.walk figcaption{font-size:.8rem;color:var(--ink-2);margin-top:10px}
.gal.wide{columns:3 260px;column-gap:16px}.gal.wide.two{columns:2 320px}.gal.wide figure{padding:12px;margin-bottom:16px}
.find{display:grid;grid-template-columns:1.55fr 1fr;background:var(--raised);border:1px solid var(--gold)}
.find.nomap{grid-template-columns:1fr}
.find iframe{display:block;width:100%;height:100%;min-height:400px;border:0;background:var(--acc-wash)}
.find .side{padding:26px 26px 22px;display:flex;flex-direction:column;gap:16px;min-width:0}
.find .ad{font:400 1.14rem/1.5 var(--serif);overflow-wrap:anywhere}
.find .ctas{margin:0}.off{list-style:none;border-top:1px solid var(--hairline)}
.off li{border-bottom:1px solid var(--hairline)}.off a{display:flex;justify-content:space-between;gap:14px;padding:12px 0;text-decoration:none;color:var(--ink);overflow-wrap:anywhere}
.off a:hover{color:var(--acc-deep)}.off span{color:var(--ink-2);font-size:.88rem;text-align:end}
@media(max-width:860px){.find{grid-template-columns:1fr}.find iframe{min-height:300px}.visit{grid-template-columns:1fr;margin-top:-56px}.visit>div{padding:16px 18px}.visit>div+div{border-inline-start:0;border-top:1px solid var(--hairline)}}
@media(max-width:767px){.rich.phx{min-height:0;padding-bottom:104px}.rich.phx .crumb{padding-bottom:64px}.rich.phx .pcred{bottom:66px}}
@media(prefers-reduced-motion:reduce){.rich .hv{display:none}}
</style>"""

JS = ("<script>(function(){var v=document.querySelector('.rich .hv');if(!v)return;var b=document.querySelector('.rich .hvb'),c=navigator.connection;"
      "if(innerWidth<768||matchMedia('(prefers-reduced-motion:reduce)').matches||(c&&c.saveData))return;var stop=false;"
      "v.src=v.getAttribute('data-src');v.addEventListener('playing',function(){v.classList.add('on');b.classList.add('on')});"
      "function go(){var p=v.play();p&&p.catch&&p.catch(function(){})}go();"
      "function lab(){b.classList.toggle('off',stop);b.setAttribute('aria-label',b.getAttribute(stop?'data-play':'data-pause'))}"
      "b.addEventListener('click',function(){stop=!stop;stop?v.pause():go();lab()});"
      "if(window.IntersectionObserver)new IntersectionObserver(function(e){if(stop)return;e[0].isIntersecting?go():v.pause()}).observe(v)})();</script>")


def hero_video(w, T, lang, esc):
    if not w:
        return ""
    s = STR[lang]
    return ('<video class="hv" data-src="%s" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
            '<button class="hvb" type="button" aria-label="%s" data-pause="%s" data-play="%s"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path class="pa" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/><path class="pl" d="M8 5l11 7-11 7z"/></svg></button>') % (esc(w[0]), esc(s[1]), esc(s[1]), esc(T["videoBtn"]))
