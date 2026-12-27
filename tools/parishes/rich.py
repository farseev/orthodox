"""Pieces of the parish pages that need more than a template: silent hero loops and the exact map.

WALKS     loops made by walk.py from the Wikimedia Commons photos in media.PHOTOS: slug -> 1-based photo numbers used.
          Files: parish/media/<slug>/walk.mp4 + walk.jpg (poster). A loop made from CC BY-SA photos is itself CC BY-SA.
          Loops from a parish's own photos are made by import_media.py and listed in photos.json.
"""
import base64, os, struct
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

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

from layout_i18n import NEW as _NEW
STR.update({_l: (_u["R"]["1"], _u["R"]["2"], _u["R"]["3"]) for _l, _u in _NEW["ui"].items()})


def walk(slug, up):
    """(mp4, poster) URLs or None"""
    if slug in WALKS:
        base = os.path.join(ROOT, "parish", "media")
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


def hero_video(w, T, lang, esc):
    if not w:
        return ""
    s = STR[lang]
    return ('<video class="hv" data-src="%s" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>'
            '<button class="hvb" type="button" aria-label="%s" data-pause="%s" data-play="%s"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
            '<path class="pa" d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/><path class="pl" d="M8 5l11 7-11 7z"/></svg></button>') % (esc(w[0]), esc(s[1]), esc(s[1]), esc(T["videoBtn"]))
