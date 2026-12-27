# Article appeal box ("give" section) and the donation link label, now for the orthodox.sg project.
from portal_i18n import T
GIVE = {
 "en": ("The project", "orthodox.sg carries no advertising and charges nothing. If these pages have been useful to you, please consider helping to keep them going."),
 "ru": ("Проект", "На orthodox.sg нет рекламы, и всё здесь бесплатно. Если эти страницы оказались вам полезны, пожалуйста, помогите им существовать и дальше."),
 "zh": ("本项目", "orthodox.sg 没有广告，也不收取任何费用。如果这些文章对您有益，恳请您帮助维持这些页面。"),
 "zh-hant": ("本計畫", "orthodox.sg 沒有廣告，也不收取任何費用。如果這些文章對您有益，懇請您幫助維持這些頁面。"),
 "ms": ("Projek ini", "orthodox.sg tiada iklan dan tidak mengenakan bayaran. Jika halaman-halaman ini berguna kepada anda, sila pertimbangkan untuk membantu memastikannya terus wujud."),
 "ta": ("இந்தத் திட்டம்", "orthodox.sg இல் விளம்பரம் இல்லை, கட்டணமும் இல்லை. இந்தப் பக்கங்கள் உங்களுக்குப் பயனுள்ளதாக இருந்தால், அவை தொடர்ந்து இருக்க உதவுங்கள்."),
 "hi": ("यह परियोजना", "orthodox.sg पर कोई विज्ञापन नहीं है और कोई शुल्क नहीं। यदि ये पृष्ठ आपके लिए उपयोगी रहे हैं, तो कृपया इन्हें चलाए रखने में सहायता करें।"),
 "id": ("Proyek ini", "orthodox.sg tidak beriklan dan tidak memungut biaya. Jika halaman-halaman ini bermanfaat bagi Anda, mohon pertimbangkan untuk membantu agar tetap berjalan."),
 "vi": ("Dự án", "orthodox.sg không có quảng cáo và không thu phí. Nếu những trang này hữu ích cho bạn, xin hãy cân nhắc giúp duy trì chúng."),
 "th": ("โครงการ", "orthodox.sg ไม่มีโฆษณาและไม่เก็บค่าใช้จ่าย หากหน้าเหล่านี้เป็นประโยชน์ต่อคุณ โปรดพิจารณาช่วยให้หน้าเหล่านี้ดำเนินต่อไป"),
 "ko": ("프로젝트", "orthodox.sg에는 광고가 없고 요금도 없습니다. 이 글들이 도움이 되셨다면, 계속 이어질 수 있도록 후원을 고려해 주세요."),
 "ja": ("このプロジェクト", "orthodox.sg には広告がなく、料金もかかりません。これらのページがお役に立ったなら、続けていけるようご支援をご検討ください。"),
 "tl": ("Ang proyekto", "Walang patalastas ang orthodox.sg at walang bayad. Kung naging kapaki-pakinabang sa iyo ang mga pahinang ito, isaalang-alang sanang tumulong upang magpatuloy ang mga ito."),
 "es": ("El proyecto", "orthodox.sg no tiene publicidad ni cobra nada. Si estas páginas le han sido útiles, considere ayudar a mantenerlas."),
 "pt": ("O projeto", "O orthodox.sg não tem publicidade nem cobra nada. Se estas páginas lhe foram úteis, considere ajudar a mantê-las."),
 "fr": ("Le projet", "orthodox.sg n'a pas de publicité et ne fait rien payer. Si ces pages vous ont été utiles, pensez à aider à les faire vivre."),
 "de": ("Das Projekt", "orthodox.sg hat keine Werbung und kostet nichts. Wenn Ihnen diese Seiten geholfen haben, helfen Sie bitte, sie weiterzuführen."),
 "el": ("Το έργο", "Το orthodox.sg δεν έχει διαφημίσεις και δεν χρεώνει τίποτα. Αν αυτές οι σελίδες σας φάνηκαν χρήσιμες, σκεφτείτε να βοηθήσετε να συνεχίσουν."),
 "ar": ("المشروع", "لا يحتوي orthodox.sg على إعلانات ولا يتقاضى أي رسوم. إن كانت هذه الصفحات قد نفعتكم، فساهموا من فضلكم في استمرارها."),
 "ro": ("Proiectul", "orthodox.sg nu are reclame și nu cere nimic. Dacă aceste pagini v-au fost de folos, vă rugăm să ajutați ca ele să continue."),
}
from portal_i18n4 import GIVE4
GIVE.update(GIVE4)
NAV = {l: T[l]["pNavGive"] for l in T}
