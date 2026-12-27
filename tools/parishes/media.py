"""Photos and videos for the parish pages.

Only material we may lawfully show:
- photos from Wikimedia Commons under free licences (hot-linked, credited with author + licence),
- YouTube videos through YouTube's own embed (click to load),
- the parish's Facebook page through Facebook's own page plugin (see design.fb_pages).
Parishes' own website/Facebook photos are not copied; a parish can send its photos when it claims its page.

PHOTOS[slug] = list of (commons file name, author, licence[, css object-position]); the first one is the hero.
REGION[key] = (commons file name, author, licence, label) - a view of the town/area, used only when the parish has
no photo of its own, and always captioned as a view of the area.
"""
from urllib.parse import quote

PHOTOS = {
    "singapore-armenian-apostolic-gregory-illuminator": [
        ("Singapore Armenian-Church-01.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0"),
        ("Armenian Church Singapore exterior.JPG", "Iloilo Wanderer", "CC BY-SA 4.0"),
        ("Singapore Armenian-Church-02.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0"),
        ("Armenian Church during the Singapore Night Festival 2024 - 01.jpg", "Sgconlaw", "CC BY-SA 4.0"),
    ],
    "kuala-lumpur-archangel-michael": [
        ("St. Michael the Archangel Russian Orthodox Church, Kuala Lumpur (1).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("St. Michael the Archangel Russian Orthodox Church, Kuala Lumpur (2).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("St. Michael the Archangel Russian Orthodox Church, Kuala Lumpur (4).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("St. Michael the Archangel Russian Orthodox Church, Kuala Lumpur (6).jpg", "Radosław Botev", "CC BY 3.0 PL"),
    ],
    "bangkok-nicholas": [
        ("Saint Nicholas Orthodox church in Bangkok (1).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("Saint Nicholas Orthodox church in Bangkok (6).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("Saint Nicholas Orthodox church in Bangkok (4).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("Saint Nicholas Orthodox church in Bangkok (7).jpg", "Radosław Botev", "CC BY 3.0 PL"),
        ("Saint Nicholas Orthodox church in Bangkok (11).jpg", "Radosław Botev", "CC BY 3.0 PL"),
    ],
    "pattaya-all-saints": [
        ("Храм Всех Святых в Паттайе в 2018 году (2).jpg", "Andrei Zavialov", "CC BY-SA 2.0"),
        ("Всехсвятский храм в Паттайе.jpg", "Dmitrii Loktionov", "CC BY 2.0"),
        ("Интерьер Всехсвятского храма в Паттайе.jpg", "Dmitrii Loktionov", "CC BY 2.0"),
        ("Храм Всех Святых в Паттайе в 2018 году.jpg", "Andrei Zavialov", "CC BY-SA 2.0"),
    ],
    "phuket-life-giving-trinity": [
        ("Holy Trinity Church in Phuket.jpg", "Jamie Monk", "CC BY-SA 2.0"),
        ("St. Innocent college and Holy Trinity Orthodox Church in Phuket.jpg", "Jamie Monk", "CC BY-SA 2.0"),
    ],
    "koh-samui-ascension": [
        ("Храм Вознесения Господня, вид с моря.jpg", "Александр Семынин", "CC BY-SA 3.0"),
        ("Фото храма.jpg", "Father Aleksey", "CC BY-SA 3.0"),
        ("Храм Вознесения Господня, вид снутри.jpg", "Father Aleksey", "CC BY-SA 3.0"),
    ],
    "chiang-mai-vladimir": [
        ("St. Vladimir Russian Orthodox Church in Chiang Mai.jpg", "Ralph Apeldoorn", "CC BY 2.0"),
    ],
    "ratchaburi-dormition-monastery": [
        ("DSCF1155 (15278401672).jpg", "egor347", "CC BY-SA 2.0"),
        ("DSCF1149 (15255859206).jpg", "egor347", "CC BY-SA 2.0"),
    ],
    "yangon-armenian-apostolic-john-baptist": [
        ("Armenian Church in Yangon (Myanmar) (28628469950).jpg", "Sasha India", "CC BY 2.0"),
        ("Armenian Church in Yangon (Myanmar) (28296012384).jpg", "Sasha India", "CC BY 2.0"),
        ("Armenian Apostolic Church of St. John the Baptist Yangon interior.jpg", "Munfarid1", "CC BY-SA 4.0"),
    ],
}

REGION = {}       # filled in below
PARISH_REGION = {}

# YouTube: (video id, title, channel). Embedded with YouTube's player; nothing is copied. Length, date, channel and best preview
# picture are in videos.json. Check that the video shows THIS church: "Holy Resurrection" (pDkNseC0PFU) was a parish in Maryland, USA.
VIDEOS = {
    "hua-hin-royal-passion-bearers": [("Ocg_70nxZGc", "Храм Святых Царственных Страстотерпцев. Хуа Хин. Таиланд", "Vitaliy Tsoy")],
    "bangkok-nicholas": [("N3ORXwVPiTE", "Престольные торжества Свято-Николаевского собора гор. Бангкока и 15-летие Православия в Таиланде", "OrthodoxThailand")],
    "pattaya-all-saints": [("ZO9cJnvcZK4", "Таиланд. Паттайя. Храм Всех Святых. Февраль 2020", "Подлядье")],
    "pattaya-protection-mother-god": [("Y3NZ7ozW5K0", "Храм Покрова Пресвятой Богородицы в Паттайе", "RDEM Moto")],
    "phuket-life-giving-trinity": [("KwLEeI0BBfc", "Храм святой Троицы на Пхукете", "Град Небесный")],
    "koh-samui-ascension": [("ZkOgRPspKew", "Храм Вознесения Господня, остров Самуи, Таиланд", "Православные песнопения")],
    "koh-phangan-seraphim-sarov": [("OVjFbDpN4E0", "В Таиланде состоялось освящение церкви преподобного Серафима Саровского на острове Панган", "tvsoyuz")],
    "koh-chang-sergius-radonezh": [("UnImA5AtX2c", "Освящение храма св. Сергия Радонежского, Ко Чанг", "Приход online")],
    "chiang-mai-vladimir": [("3gTP93uY2LU", "Russian Orthodox church in Chiang Mai, Thailand", "Igor Klokov")],
    "ratchaburi-dormition-monastery": [("vG8RG0yxhRQ", "Свято-Успенский монастырь в Таиланде", "Школа Православного Миссионера")],
    "sihanoukville-panteleimon": [("1AbVUMCqJL8", "5-летие колокольни храма святого Пантелеимона в Сиануквиле", "Храм святого Пантелеимона, г. Сиануквиль")],
    "yangon-armenian-apostolic-john-baptist": [("-lubCOwbqO8", "Oct. 4, 2014, Armenian Church, Yangon", "Armenian Church Yangon")],
    "vung-tau-kazan-icon-mother-god": [("fE5MEIXbUAw", "Orthodoxy in Vung Tau / Православные в Вунгтау", "Orthodoxy in Vietnam")],
    "ho-chi-minh-city-protection-mother-god": [("26_p0ZVPmQw", "Вьетнам. «Глобус Православия» с Марией Бутиной", "Православный приход Покрова в Хошимине")],
    "tagaytay-christ-saviour": [("KZHgQPz-9yo", "Orthodox Church in Tagaytay City Philippines", "Philippine Orthodox Church")],
    "davao-city-blessed-matrona-moscow": [("9s1ZZU1cRbM", "A Meaningful Christmas: Russian Orthodox Church in Davao City Philippines", "John Ryan Dapetilla")],
    "paranaque-annunciation": [("-B1CpGD9b-4", "Celebrating the feast of the Annunciation in Philippines", "omhksea")],
    "tacloban-mark-coptic": [("oCtsUDkvNd0", "Divine Liturgy at St. Mark Coptic Orthodox Church in Tacloban, Philippines", "Smile Sense Photography")],
    "manila-mary-mark-coptic": [("TjdsoOsR8L8", "Coptic Orthodox Church Philippines", "Coptic Orthodox Church Philippines")],
    "jakarta-thomas-apostle": [("rnPcRRoUF7E", "Salam Paskah dari umat dan klerus Gereja Ortodoks Rusia Parokia St Thomas Rasul, Jakarta", "Gereja Ortodoks St. Thomas Rasul")],
    "surabaya-jonah-manchuria": [("Kspqwc965ys", "Orthodox Surabaya: Liturgi Suci Peringatan Hari Nama St. Iona dari Manchuria", "Mantap Bli")],
    "medan-demetrios": [("NFaIP8cBwr4", "St. Demetrios Orthodox Church Medan | Kristus T'lah Lahir, Muliakanlah Dia", "Orthodox Indonesia Official")],
    "surakarta-trinity-gereja-indonesia": [("V2HU7gO2CAc", "Ibadah Paskah Kebangkitan Yesus Kristus - Gereja Orthodox Indonesia", "Gereja Orthodox Solo")],
    "bekasi-vladimir": [("uaqor2-n3l8", "Cuplikan Perayaan Malam Paskah di Gereja Ortodoks Rusia, Gereja St. Vladimir, Bekasi", "Ada Ada Adja Channel")],
    "singapore-armenian-apostolic-gregory-illuminator": [("C1inPb-Xq3U", "Armenian Church", "Roots Sg")],
    "singapore-st-mark-coptic": [("FuKc_C7sm14", "Holy Family Flight to Egypt - Global Coptic Day - St. Mark Coptic Orthodox Church, Singapore", "Saint Mark Coptic Orthodox Church - Singapore")],
    "singapore-st-thomas-syrian": [("LkxB8V63Nk0", "Holy Qurbana", "St. Thomas Orthodox Syrian Cathedral")],
    "kuala-lumpur-archangel-michael": [("ewX2DwUV-2c", "Nativity of Christ 2025 | St Michael the Archangel Russian Orthodox Church Kuala Lumpur", "Fernandez Fredzex")],
    "kuala-lumpur-mary-theotokos": [("84zZ6rV0V6w", "St. Mary's Orthodox Cathedral, Kuala Lumpur", "Jacob Melvin")],
    "bangkok-mark-george-coptic": [("SxeT2bbdQ9E", "HE Metropolitan Youssef: Divine Liturgy at St Mark & St George Church Bangkok", "His Eminence Metropolitan Youssef")],
}


def licence_url(lic):
    l = lic.lower().replace("cc ", "")
    parts = l.split()
    if lic.lower().startswith("cc ") and len(parts) >= 2:
        kind, ver = parts[0], parts[1]
        juris = parts[2] if len(parts) > 2 else ""
        return "https://creativecommons.org/licenses/%s/%s/%s" % (kind, ver, (juris + "/") if juris else "")
    return ""


def commons(fn, width=1600):
    f = fn.replace(" ", "_")
    return ("https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=%d" % (quote(f), width),
            "https://commons.wikimedia.org/wiki/File:%s" % quote(f))


def _img(t, width, label=""):
    fn, author, lic = t[0], t[1], t[2]
    src, page = commons(fn, width)
    return {"src": src, "page": page, "author": author, "lic": lic, "licurl": licence_url(lic) or page,
            "pos": t[3] if len(t) > 3 and not label else "", "title": fn.rsplit(".", 1)[0], "label": label,
            "thumb": commons(fn, 960)[0]}


def media(slug):
    out = {"photos": [], "region": None, "videos": VIDEOS.get(slug, [])}
    for i, t in enumerate(PHOTOS.get(slug, [])):
        out["photos"].append(_img(t, 1920 if i == 0 else 1280))
    if not out["photos"] and slug in PARISH_REGION and PARISH_REGION[slug] in REGION:
        r = REGION[PARISH_REGION[slug]]
        out["region"] = _img(r, 1920, label=r[3])
    return out

REGION.update({
    "sg": ("Skylines of the Central Business District, Singapore at dusk.jpg", "Basile Morin", "CC BY-SA 4.0", "Singapore at dusk"),
    "kl": ("Kuala Lumpur Malaysia Skyline-01.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0", "Kuala Lumpur"),
    "jb": ("Johor Bahru city in 2015.jpg", "Azharsofii", "CC BY-SA 4.0", "Johor Bahru"),
    "penang": ("Penang Malaysia- House-in-Leith-Street-01.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0", "George Town, Penang"),
    "pd": ("Saujana Beach, Port Dickson (2).jpg", "AyyanD", "CC BY-SA 4.0", "Port Dickson, Negeri Sembilan"),
    "melaka": ("Malacca Malaysia Pittoresque-houses-along-Sungai-Melaka-01.jpg", "CEphoto, Uwe Aranas", "CC BY-SA 3.0", "Melaka River"),
    "kk": ("Kota Kinabalu waterfront, 2024 (01).jpg", "Bahnfrend", "CC BY-SA 4.0", "Kota Kinabalu waterfront"),
    "jakarta": ("Jakarta Panorama.jpg", "Gunawan Kartapranata", "CC BY-SA 3.0", "Jakarta"),
    "solo": ("Surakarta City Hall.jpg", "Meursault2004", "CC BY-SA 3.0", "Surakarta (Solo)"),
    "bandung": ("Bandung city at night (2517163687).jpg", "Syed Abdul Khaliq", "CC BY 2.0", "Bandung at night"),
    "jayapura": ("Jayapura Bay - panoramio.jpg", "patargogo", "CC BY 3.0", "Jayapura Bay, Papua"),
    "bukit": ("Indian Ocean, Bukit, Bali, Indonesia.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Bukit peninsula, Bali"),
    "singaraja": ("Singaraja 200507-1.jpg", "Wikimedia Commons contributor", "CC BY-SA 3.0", "Singaraja, Bali"),
    "medan": ("Medan skyline (2022).jpg", "Brm12", "CC BY-SA 4.0", "Medan, North Sumatra"),
    "surabaya": ("Surabaya City Hall by Yamin Nathaniel.jpg", "consigliere ivan", "CC BY-SA 2.0", "Surabaya, East Java"),
    "merapi": ("Boyolali 2022 - Selo village - farms and Merapi.jpg", "Aisha Tanduk", "CC BY-SA 4.0", "Mount Merapi from Selo, Boyolali"),
    "malang": ("Malang city.jpg", "Uliyanti", "CC BY-SA 4.0", "Malang, East Java"),
    "tomohon": ("Lokon-Sulawesi-Tomohon-I-31032009.JPG", "Lofor", "CC BY-SA 3.0", "Mount Lokon, Tomohon"),
    "toba": ("Toba Lake, seen from Merek.jpg", "Hendypernando", "CC BY-SA 4.0", "Lake Toba, North Sumatra"),
    "tarutung": ("Kecamatan Tarutung, Tapanuli Utara.jpg", "Christian Advs Sltg", "CC BY-SA 4.0", "Tarutung, North Tapanuli"),
    "nias": ("Sorake Beach - panoramio.jpg", "hotmahtg", "CC BY-SA 3.0", "Sorake Beach, Nias"),
    "pattaya": ("Pattaya Bay, Pattaya Beach, Thailand.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Pattaya Bay"),
    "phangan": ("Phasawan viewpoint Ko Pha Ngan 1.jpg", "kallerna", "CC BY-SA 4.0", "Ko Pha Ngan"),
    "kochang": ("Klong Prao Beach, west coast of Ko Chang Island, Thailand.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Klong Prao Beach, Ko Chang"),
    "huahin": ("02 Hua Hin Beach.jpg", "Elmschrat", "CC0", "Hua Hin beach"),
    "sangkhla": ("Nong Lu, Sangkhla Buri District, Kanchanaburi, Thailand - panoramio (1).jpg", "::::=UT=::::", "CC BY-SA 3.0", "Sangkhla Buri, Kanchanaburi"),
    "bangkok": ("Bangkok skyline, Bangkok, Thailand.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Bangkok"),
    "phnompenh": ("Riverside Park, Phnom Penh.jpg", "Christophe95", "CC BY-SA 4.0", "Phnom Penh riverside"),
    "sihanouk": ("Sihanoukville - Prek Treng beach 01.jpg", "Dmitry Makeev", "CC BY-SA 4.0", "Sihanoukville coast"),
    "vientiane": ("Vientiane - Mekong - 0001.jpg", "Stefan Fussan", "CC BY-SA 3.0", "The Mekong at Vientiane"),
    "yangon": ("2016 Rangun, Jezioro Kandawgyi (02).jpg", "Marcin Konsek", "CC BY-SA 4.0", "Kandawgyi Lake, Yangon"),
    "vungtau": ("Bai Truoc Vung Tau.jpg", "NDTK08", "CC BY 4.0", "Bãi Trước, Vung Tau"),
    "hcmc": ("Río Saigón, Ciudad Ho Chi Minh, Vietnam, 2013-08-14, DD 01.JPG", "Diego Delso", "CC BY-SA 3.0", "Saigon River, Ho Chi Minh City"),
    "hanoi": ("Hanoi, Vietnam, Sunset at Hoan Kiem Lake.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Hoan Kiem Lake, Hanoi"),
    "nhatrang": ("Hòn Nội, Nha Trang Bay, Vietnam.jpg", "Minh Duc Ly", "Public domain", "Nha Trang Bay"),
    "taal": ("Taal Lake & Volcano from Tagaytay, Jul 2025 (1).jpg", "Ralff Nestor Nacor", "CC BY-SA 4.0", "Taal Lake from Tagaytay"),
    "manila": ("Iconic Manila Bay sunset, Manila, Philippines.jpg", "Vyacheslav Argenberg", "CC BY 4.0", "Manila Bay"),
    "cebu": ("Cebu downtown, capitol view from Tops Lookout (Cebu City; 09-06-2022).jpg", "Patrickroque01", "CC BY-SA 4.0", "Cebu City from Tops Lookout"),
    "boracay": ("Boracay White Beach in day (985286231).jpg", "Angelo Juan Ramos", "CC BY 2.0", "White Beach, Boracay"),
    "davao": ("Mount Apo view from Aeon Tower (Davao City; 11-26-2021).jpg", "patrickroque01", "CC BY-SA 4.0", "Mount Apo from Davao City"),
    "apo": ("Mount Apo from air (Davao City; 11-24-2021).jpg", "patrickroque01", "CC BY-SA 4.0", "Mount Apo"),
    "sarangani": ("Sarangani Bay protected seascape 3.jpg", "Michael E. Peligro", "CC BY-SA 4.0", "Sarangani Bay"),
    "surigao": ("Aerial Photo of Surigao City (Coast Guard2).jpg", "Philippine Coast Guard", "Public domain", "Surigao City"),
    "leyte": ("Beautiful Landscape at Tanauan, Leyte.jpg", "John Nathaniel Calvara", "CC BY 3.0", "Tanauan, Leyte"),
    "banahaw": ("Mount Banahaw volcano complex as seen from Cardona, Rizal.jpg", "Ramon FVelasquez", "CC BY-SA 3.0", "Mount Banahaw"),
    "masbate": ("Masbate 1.jpg", "Marife.altabano", "CC BY-SA 4.0", "Masbate"),
    "makiling": ("Mount Makiling.jpg", "JHSolis", "CC BY-SA 4.0", "Mount Makiling, Laguna"),
    "lakesebu": ("The picturesque view of Lake Sebu..JPG", "GinaD", "CC BY-SA 3.0", "Lake Sebu, South Cotabato"),
    "makati": ("Makati Skyline from Skyway.jpg", "Lawrence Ruiz", "CC BY-SA 4.0", "Makati skyline"),
    "qc": ("Katipunan area with Eastwood (view from SMDC Blue) (Quezon City and Marikina)(2017-09-06).jpg", "Patrickroque01", "CC BY-SA 4.0", "Quezon City"),
    "sorsogon": ("Hidden Falls of Sorsogon.jpg", "Klienneeco", "CC BY-SA 4.0", "Sorsogon"),
    "cavite": ("Mount Pico De Loro.jpg", "Ervin Malicdem", "CC BY-SA 4.0", "Mount Pico de Loro, Cavite"),
    "tacloban": ("San Juanico Bridge.2024.jpg", "Gcabig2024", "CC BY-SA 4.0", "San Juanico Bridge, Leyte"),
})
_R = {
    "sg": ["singapore-holy-resurrection", "singapore-st-thomas-syrian", "singapore-st-marys-jacobite-syrian", "singapore-st-mark-coptic"],
    "kl": ["kuala-lumpur-mary-theotokos", "kuala-lumpur-mary-archangel-michael-coptic"], "jb": ["johor-bahru-annunciation"],
    "penang": ["penang-george-victory-bearer"], "pd": ["lukut-andrew-first-called"], "melaka": ["melaka-mary-mark-coptic"],
    "kk": ["kota-kinabalu-coptic-community"], "jakarta": ["bekasi-vladimir", "jakarta-thomas-apostle", "east-jakarta-epiphany", "jakarta-mary-coptic"],
    "solo": ["surakarta-meeting-lord", "surakarta-trinity-gereja-indonesia"], "bandung": ["bandung-orthodox-parish"],
    "jayapura": ["jayapura-athanasius-great", "jayapura-nicholas-wonderworker"], "bukit": ["ungasan-sergius-radonezh"], "singaraja": ["singaraja-nicholas-myra"],
    "medan": ["medan-sergius-radonezh", "medan-benedict-nursia", "medan-demetrios", "deli-serdang-theotokos-monastery"],
    "surabaya": ["surabaya-jonah-manchuria", "gresik-seraphim-sarov", "surabaya-mark-virgin-mary-coptic"], "merapi": ["boyolali-basil-great"],
    "malang": ["malang-cosmas-aetolia", "malang-archangel-michael-moses-black-coptic"], "tomohon": ["tomohon-paraskeva"], "toba": ["sumbul-agios-ephraim"],
    "tarutung": ["tarutung-aghia-evdokia"], "nias": ["nias-island-martha"], "pattaya": ["pattaya-protection-mother-god"],
    "phangan": ["koh-phangan-seraphim-sarov"], "kochang": ["koh-chang-sergius-radonezh"], "huahin": ["hua-hin-royal-passion-bearers"],
    "sangkhla": ["sangkhlaburi-james-apostle-orphanage"], "bangkok": ["bangkok-mark-george-coptic"], "phnompenh": ["phnom-penh-george-victory-bearer"],
    "sihanouk": ["sihanoukville-panteleimon"], "vientiane": ["vientiane-alexander-nevsky"], "yangon": ["yangon-transfiguration-lord"],
    "vungtau": ["vung-tau-kazan-icon-mother-god"], "hcmc": ["ho-chi-minh-city-protection-mother-god"], "hanoi": ["hanoi-xenia-petersburg"],
    "nhatrang": ["nha-trang-nicholas-wonderworker"], "taal": ["tagaytay-christ-saviour"],
    "manila": ["paranaque-iveron-icon-mother-god", "paranaque-annunciation", "manila-mary-mark-coptic"], "cebu": ["cebu-nicholas-wonderworker"],
    "boracay": ["boracay-trinity"], "davao": ["davao-city-blessed-matrona-moscow", "matina-royal-martyrs-mission-center"],
    "apo": ["kinabalan-thomas-apostle", "kapehan-john-shanghai", "kiblawan-archangel-michael", "talas-epiphany", "mamakao-nativity-virgin",
            "meocan-martyr-isidore", "santo-nino-luke", "malibatuan-anne", "little-baguio-helena", "mahongok-archangel-michael",
            "makalangot-seraphim-sarov", "salasang-peter-paul", "arakan-nativity-theotokos", "hagonoy-isidore-chios", "sta-maria-john-maximovitch-chapel"],
    "sarangani": ["general-santos-resurrection-christ", "magula-elijah-prophet", "alabel-blessed-isidore-rostov", "maitum-icon-mother-god",
                  "kayupo-nicholas-wonderworker", "kiamba-john-shanghai", "banate-dormition-theotokos"],
    "lakesebu": ["lake-sebu-resurrection", "lambayong-ignatius-god-bearer", "tampakan-catherine"], "surigao": ["surigao-george-victory-bearer"],
    "leyte": ["palo-nicholas-serbia"], "banahaw": ["lawigue-mission-seraphim-sarov"], "masbate": ["cataingan-theotokos-monastery"],
    "makiling": ["los-banos-trinity", "siniloan-cross"], "makati": ["makati-george-chapel"], "qc": ["quezon-city-nectarios-chapel"],
    "sorsogon": ["sorsogon-eleftherios-chapel"], "cavite": ["trece-martires-theotokos", "tanza-mission"], "tacloban": ["tacloban-mark-coptic"],
}
for _k, _v in _R.items():
    for _s in _v:
        PARISH_REGION[_s] = _k
