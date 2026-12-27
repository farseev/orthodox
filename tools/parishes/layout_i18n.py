"""Wording of the parish page layout (calendar, gallery, footer). English is the source; the rest is machine-translated - please review."""
KEYS = ("cal", "calNote", "calNoteSvc", "prevW", "nextW", "visit", "close", "prev", "next", "photosN", "more", "dirPage", "askTimes")
_S = {
 "en": ("Service calendar", "Feasts and fasting follow the old-style (Julian) calendar of the Russian tradition. Tap a day for its saints and readings.",
        "The parish's regular services are shown on their days.", "Previous week", "Next week", "Plan your visit", "Close", "Previous photo", "Next photo", "Photos: {n}", "Show all photos",
        "Parish page on orthodox.sg", "Contact the parish for service times"),
 "ru": ("Календарь богослужений", "Праздники и посты указаны по старому стилю, как в Русской Церкви. Нажмите на день, чтобы открыть святых и чтения.",
        "Постоянные богослужения прихода отмечены в свои дни.", "Предыдущая неделя", "Следующая неделя", "Как посетить храм", "Закрыть", "Предыдущее фото", "Следующее фото", "Фотографии: {n}", "Показать все фотографии",
        "Страница прихода на orthodox.sg", "Время служб уточняйте в приходе"),
 "zh": ("礼仪日历", "节日与斋期按俄罗斯传统的旧历（儒略历）标示。点按某一天可查看当日圣人与读经。", "堂区的固定礼仪标在相应的日子。", "上一周", "下一周", "计划您的到访", "关闭", "上一张照片", "下一张照片", "照片：{n}", "显示全部照片", "orthodox.sg 上的堂区页面", "礼仪时间请联系堂区"),
 "zh-hant": ("禮儀日曆", "節日與齋期按俄羅斯傳統的舊曆（儒略曆）標示。點按某一天可查看當日聖人與讀經。", "堂區的固定禮儀標在相應的日子。", "上一週", "下一週", "計劃您的到訪", "關閉", "上一張照片", "下一張照片", "照片：{n}", "顯示全部照片", "orthodox.sg 上的堂區頁面", "禮儀時間請聯絡堂區"),
 "ms": ("Kalendar ibadat", "Hari raya dan puasa mengikut kalendar lama (Julian) tradisi Rusia. Ketik sesuatu hari untuk melihat orang kudus dan bacaannya.", "Ibadat tetap paroki ditunjukkan pada harinya.", "Minggu sebelumnya", "Minggu berikutnya", "Rancang lawatan anda", "Tutup", "Foto sebelumnya", "Foto berikutnya", "Foto: {n}", "Tunjukkan semua foto", "Halaman paroki di orthodox.sg", "Hubungi paroki untuk waktu ibadat"),
 "ta": ("வழிபாட்டு நாட்காட்டி", "திருவிழாக்களும் நோன்புகளும் ரஷ்ய மரபின் பழைய (ஜூலியன்) நாட்காட்டிப்படி உள்ளன. ஒரு நாளைத் தட்டினால் அந்நாளின் புனிதர்களையும் வாசகங்களையும் காணலாம்.", "பங்கின் வழக்கமான வழிபாடுகள் அந்தந்த நாட்களில் காட்டப்பட்டுள்ளன.", "முந்தைய வாரம்", "அடுத்த வாரம்", "வருகையைத் திட்டமிடுங்கள்", "மூடு", "முந்தைய படம்", "அடுத்த படம்", "படங்கள்: {n}", "எல்லாப் படங்களையும் காட்டு", "orthodox.sg இல் பங்கின் பக்கம்", "வழிபாட்டு நேரங்களுக்குப் பங்கைத் தொடர்புகொள்ளுங்கள்"),
 "hi": ("आराधना कैलेंडर", "पर्व और उपवास रूसी परंपरा के पुराने (जूलियन) कैलेंडर के अनुसार हैं। किसी दिन को छूकर उस दिन के संत और पाठ देखें।", "पल्ली की नियमित आराधनाएँ अपने-अपने दिन पर दिखाई गई हैं।", "पिछला सप्ताह", "अगला सप्ताह", "अपनी यात्रा की योजना बनाएँ", "बंद करें", "पिछली तस्वीर", "अगली तस्वीर", "तस्वीरें: {n}", "सभी तस्वीरें दिखाएँ", "orthodox.sg पर पल्ली का पृष्ठ", "आराधना के समय के लिए पल्ली से संपर्क करें"),
 "id": ("Kalender ibadah", "Hari raya dan puasa mengikuti kalender lama (Julian) tradisi Rusia. Ketuk suatu hari untuk melihat para kudus dan bacaannya.", "Ibadah tetap paroki ditampilkan pada harinya.", "Minggu sebelumnya", "Minggu berikutnya", "Rencanakan kunjungan Anda", "Tutup", "Foto sebelumnya", "Foto berikutnya", "Foto: {n}", "Tampilkan semua foto", "Halaman paroki di orthodox.sg", "Hubungi paroki untuk jadwal ibadah"),
 "vi": ("Lịch phụng vụ", "Các lễ và ngày chay theo lịch cũ (lịch Julius) của truyền thống Nga. Chạm vào một ngày để xem các thánh và bài đọc.", "Các giờ lễ thường kỳ của giáo xứ được ghi vào đúng ngày.", "Tuần trước", "Tuần sau", "Chuẩn bị đến thăm", "Đóng", "Ảnh trước", "Ảnh sau", "Ảnh: {n}", "Hiện tất cả ảnh", "Trang giáo xứ trên orthodox.sg", "Liên hệ giáo xứ để biết giờ lễ"),
 "th": ("ปฏิทินพิธีกรรม", "วันฉลองและการถือศีลอดเป็นไปตามปฏิทินเก่า (จูเลียน) ของธรรมเนียมรัสเซีย แตะวันที่เพื่อดูนักบุญและบทอ่านประจำวัน", "พิธีประจำของวัดแสดงไว้ในวันนั้น ๆ", "สัปดาห์ก่อนหน้า", "สัปดาห์ถัดไป", "วางแผนการเยี่ยมชม", "ปิด", "ภาพก่อนหน้า", "ภาพถัดไป", "ภาพถ่าย: {n}", "แสดงภาพทั้งหมด", "หน้าของวัดบน orthodox.sg", "ติดต่อวัดเพื่อสอบถามเวลาพิธี"),
 "ko": ("예배 달력", "축일과 재는 러시아 전통의 구력(율리우스력)을 따릅니다. 날짜를 누르면 그날의 성인과 독서를 볼 수 있습니다.", "본당의 정기 예배는 해당 요일에 표시됩니다.", "이전 주", "다음 주", "방문 안내", "닫기", "이전 사진", "다음 사진", "사진: {n}", "사진 모두 보기", "orthodox.sg의 본당 페이지", "예배 시간은 본당에 문의하세요"),
 "ja": ("奉神礼カレンダー", "祭日と斎はロシアの伝統の旧暦（ユリウス暦）によります。日付を押すと、その日の聖人と読みが開きます。", "教会の定例の奉神礼は、その曜日に表示しています。", "前の週", "次の週", "訪問のご案内", "閉じる", "前の写真", "次の写真", "写真：{n}", "すべての写真を表示", "orthodox.sg の教会ページ", "奉神礼の時刻は教会にお問い合わせください"),
 "tl": ("Kalendaryo ng mga serbisyo", "Ang mga kapistahan at pag-aayuno ay ayon sa lumang kalendaryong Julian ng tradisyong Ruso. Pindutin ang isang araw para sa mga santo at pagbasa nito.", "Nakatala sa kani-kanilang araw ang mga regular na serbisyo ng parokya.", "Nakaraang linggo", "Susunod na linggo", "Planuhin ang pagbisita", "Isara", "Nakaraang larawan", "Susunod na larawan", "Mga larawan: {n}", "Ipakita ang lahat ng larawan", "Pahina ng parokya sa orthodox.sg", "Makipag-ugnayan sa parokya para sa oras ng mga serbisyo"),
 "es": ("Calendario de oficios", "Las fiestas y los ayunos siguen el calendario antiguo (juliano) de la tradición rusa. Toque un día para ver sus santos y lecturas.", "Los oficios habituales de la parroquia aparecen en sus días.", "Semana anterior", "Semana siguiente", "Prepare su visita", "Cerrar", "Foto anterior", "Foto siguiente", "Fotos: {n}", "Mostrar todas las fotos", "Página de la parroquia en orthodox.sg", "Consulte los horarios con la parroquia"),
 "pt": ("Calendário dos ofícios", "As festas e os jejuns seguem o calendário antigo (juliano) da tradição russa. Toque num dia para ver os santos e as leituras.", "Os ofícios habituais da paróquia aparecem nos seus dias.", "Semana anterior", "Semana seguinte", "Prepare a sua visita", "Fechar", "Foto anterior", "Foto seguinte", "Fotos: {n}", "Mostrar todas as fotos", "Página da paróquia em orthodox.sg", "Contacte a paróquia para saber os horários"),
 "fr": ("Calendrier des offices", "Les fêtes et les jeûnes suivent l’ancien calendrier (julien) de la tradition russe. Touchez un jour pour voir ses saints et ses lectures.", "Les offices réguliers de la paroisse sont indiqués à leur jour.", "Semaine précédente", "Semaine suivante", "Préparer votre visite", "Fermer", "Photo précédente", "Photo suivante", "Photos : {n}", "Afficher toutes les photos", "Page de la paroisse sur orthodox.sg", "Contactez la paroisse pour les horaires"),
 "de": ("Gottesdienstkalender", "Feste und Fasten folgen dem alten (julianischen) Kalender der russischen Tradition. Tippen Sie auf einen Tag, um Heilige und Lesungen zu sehen.", "Die regelmäßigen Gottesdienste der Gemeinde stehen an ihren Tagen.", "Vorherige Woche", "Nächste Woche", "Ihren Besuch planen", "Schließen", "Vorheriges Foto", "Nächstes Foto", "Fotos: {n}", "Alle Fotos anzeigen", "Seite der Gemeinde auf orthodox.sg", "Gottesdienstzeiten bitte bei der Gemeinde erfragen"),
 "el": ("Ημερολόγιο ακολουθιών", "Οι εορτές και οι νηστείες ακολουθούν το παλαιό (ιουλιανό) ημερολόγιο της ρωσικής παράδοσης. Πατήστε μια ημέρα για τους αγίους και τα αναγνώσματά της.", "Οι τακτικές ακολουθίες της ενορίας σημειώνονται στις ημέρες τους.", "Προηγούμενη εβδομάδα", "Επόμενη εβδομάδα", "Σχεδιάστε την επίσκεψή σας", "Κλείσιμο", "Προηγούμενη φωτογραφία", "Επόμενη φωτογραφία", "Φωτογραφίες: {n}", "Εμφάνιση όλων των φωτογραφιών", "Η σελίδα της ενορίας στο orthodox.sg", "Επικοινωνήστε με την ενορία για τις ώρες"),
 "ar": ("تقويم الصلوات", "الأعياد والأصوام بحسب التقويم القديم (اليولياني) في التقليد الروسي. اضغط على يوم لترى قدّيسيه وقراءاته.", "تظهر صلوات الرعية المنتظمة في أيامها.", "الأسبوع السابق", "الأسبوع التالي", "خطّط لزيارتك", "إغلاق", "الصورة السابقة", "الصورة التالية", "الصور: {n}", "عرض كل الصور", "صفحة الرعية على orthodox.sg", "تواصل مع الرعية لمعرفة مواعيد الصلوات"),
 "ro": ("Calendarul slujbelor", "Sărbătorile și posturile urmează calendarul vechi (iulian) al tradiției ruse. Atingeți o zi pentru sfinții și citirile ei.", "Slujbele obișnuite ale parohiei sunt trecute în zilele lor.", "Săptămâna anterioară", "Săptămâna următoare", "Pregătiți-vă vizita", "Închide", "Fotografia anterioară", "Fotografia următoare", "Fotografii: {n}", "Arată toate fotografiile", "Pagina parohiei pe orthodox.sg", "Contactați parohia pentru orele slujbelor"),
}
STR = {l: dict(zip(KEYS, v)) for l, v in _S.items()}
assert all(len(v) == len(KEYS) for v in _S.values())
import json as _json, os as _os
NEW = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "new_langs.json"), encoding="utf-8"))   # my, km, lo, ml: wording outside i18n/<code>.json, and feast names
STR.update({_l: dict(_u["L"]) for _l, _u in NEW["ui"].items()})

for _l, _t in {"en": "Watch on YouTube",
    "ru": "Смотреть на YouTube",
    "zh": "在 YouTube 上观看",
    "zh-hant": "在 YouTube 上觀看",
    "ms": "Tonton di YouTube",
    "ta": "YouTube இல் பார்க்க",
    "hi": "YouTube पर देखें",
    "id": "Tonton di YouTube",
    "vi": "Xem trên YouTube",
    "th": "ดูบน YouTube",
    "ko": "YouTube에서 보기",
    "ja": "YouTube で見る",
    "tl": "Panoorin sa YouTube",
    "es": "Ver en YouTube",
    "pt": "Ver no YouTube",
    "fr": "Regarder sur YouTube",
    "de": "Auf YouTube ansehen",
    "el": "Δείτε το στο YouTube",
    "ar": "شاهد على YouTube",
    "ro": "Vedeți pe YouTube"}.items():
    STR[_l]["onYt"] = _t
