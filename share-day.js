/* orthodox.sg: a link to the day (or week) on screen, and the Share window.
   Used by calendar.html, fasting.html, liturgy.html, russian-orthodox-church.html and every parish page with a service calendar.
   Loaded before the script of the page, which calls:
     DayShare.start(todayFn)   the day to open: ?date=YYYY-MM-DD if the link has one, else today
     DayShare.sync(iso)        after every change of day: writes the day into the address bar, so the address itself can be shared
     DayShare.button(el, {kind: "day" | "week", ctx: fn})   makes el the Share button; fn returns {url, text, title}
     DayShare.url(hash)        the public link to the day on screen, in the language on screen
   The date is always in the address. So that nobody gets stuck on an old day, a day that was simply "today" is marked in
   history.state: when the browser reloads or restores that tab later, it opens on the new today. A link that somebody
   was sent has no such mark and always opens on its own day. */
window.DayShare = (function () {
  'use strict';
  var SITE = 'https://orthodox.sg';
  /* button, title for a day, title for a week, copy, copied, other apps, e-mail, close */
  var T = {
    en: ['Share', 'Share this day', 'Share this week', 'Copy link', 'Link copied', 'More apps', 'Email', 'Close'],
    ru: ['Поделиться', 'Поделиться этим днём', 'Поделиться этой неделей', 'Скопировать ссылку', 'Ссылка скопирована', 'Другие приложения', 'Эл. почта', 'Закрыть'],
    zh: ['分享', '分享这一天', '分享这一周', '复制链接', '链接已复制', '更多应用', '电子邮件', '关闭'],
    'zh-hant': ['分享', '分享這一天', '分享這一週', '複製連結', '連結已複製', '更多應用程式', '電子郵件', '關閉'],
    ms: ['Kongsi', 'Kongsi tarikh ini', 'Kongsi minggu yang dipilih', 'Salin pautan', 'Pautan disalin', 'Aplikasi lain', 'E-mel', 'Tutup'],
    ta: ['பகிர்', 'இந்த நாளைப் பகிரவும்', 'இந்த வாரத்தைப் பகிரவும்', 'இணைப்பை நகலெடு', 'இணைப்பு நகலெடுக்கப்பட்டது', 'பிற செயலிகள்', 'மின்னஞ்சல்', 'மூடு'],
    ml: ['പങ്കിടുക', 'ഈ ദിവസം പങ്കിടുക', 'ഈ ആഴ്ച പങ്കിടുക', 'ലിങ്ക് പകർത്തുക', 'ലിങ്ക് പകർത്തി', 'മറ്റ് ആപ്പുകൾ', 'ഇമെയിൽ', 'അടയ്ക്കുക'],
    hi: ['साझा करें', 'यह दिन साझा करें', 'यह सप्ताह साझा करें', 'लिंक कॉपी करें', 'लिंक कॉपी हो गया', 'अन्य ऐप', 'ईमेल', 'बंद करें'],
    id: ['Bagikan', 'Bagikan tanggal ini', 'Bagikan pekan yang dipilih', 'Salin tautan', 'Tautan disalin', 'Aplikasi lain', 'Email', 'Tutup'],
    vi: ['Chia sẻ', 'Chia sẻ ngày này', 'Chia sẻ tuần này', 'Sao chép liên kết', 'Đã sao chép liên kết', 'Ứng dụng khác', 'Email', 'Đóng'],
    th: ['แชร์', 'แชร์วันที่เลือก', 'แชร์สัปดาห์ที่เลือก', 'คัดลอกลิงก์', 'คัดลอกลิงก์แล้ว', 'แอปอื่น ๆ', 'อีเมล', 'ปิด'],
    my: ['မျှဝေရန်', 'ဤနေ့ကို မျှဝေရန်', 'ဤအပတ်ကို မျှဝေရန်', 'လင့်ခ် ကူးယူရန်', 'လင့်ခ် ကူးယူပြီးပါပြီ', 'အခြား အက်ပ်များ', 'အီးမေးလ်', 'ပိတ်ရန်'],
    km: ['ចែករំលែក', 'ចែករំលែកកាលបរិច្ឆេទនេះ', 'ចែករំលែកសប្តាហ៍ដែលបានជ្រើស', 'ចម្លងតំណ', 'បានចម្លងតំណ', 'កម្មវិធីផ្សេងទៀត', 'អ៊ីមែល', 'បិទ'],
    lo: ['ແບ່ງປັນ', 'ແບ່ງປັນວັນທີນີ້', 'ແບ່ງປັນອາທິດທີ່ເລືອກ', 'ສຳເນົາລິ້ງ', 'ສຳເນົາລິ້ງແລ້ວ', 'ແອັບອື່ນ', 'ອີເມວ', 'ປິດ'],
    ko: ['공유', '이 날짜 공유', '이 주 공유', '링크 복사', '링크가 복사되었습니다', '다른 앱', '이메일', '닫기'],
    ja: ['共有', 'この日を共有', 'この週を共有', 'リンクをコピー', 'リンクをコピーしました', 'その他のアプリ', 'メール', '閉じる'],
    tl: ['Ibahagi', 'Ibahagi ang araw na ito', 'Ibahagi ang linggong ito', 'Kopyahin ang link', 'Nakopya ang link', 'Iba pang app', 'Email', 'Isara'],
    es: ['Compartir', 'Compartir este día', 'Compartir esta semana', 'Copiar enlace', 'Enlace copiado', 'Más aplicaciones', 'Correo', 'Cerrar'],
    pt: ['Partilhar', 'Partilhar este dia', 'Partilhar esta semana', 'Copiar link', 'Link copiado', 'Mais aplicações', 'E-mail', 'Fechar'],
    fr: ['Partager', 'Partager ce jour', 'Partager cette semaine', 'Copier le lien', 'Lien copié', 'Autres applications', 'E-mail', 'Fermer'],
    de: ['Teilen', 'Diesen Tag teilen', 'Diese Woche teilen', 'Link kopieren', 'Link kopiert', 'Weitere Apps', 'E-Mail', 'Schließen'],
    el: ['Κοινοποίηση', 'Κοινοποίηση αυτής της ημέρας', 'Κοινοποίηση αυτής της εβδομάδας', 'Αντιγραφή συνδέσμου', 'Ο σύνδεσμος αντιγράφηκε', 'Άλλες εφαρμογές', 'Email', 'Κλείσιμο'],
    ar: ['مشاركة', 'مشاركة هذا اليوم', 'مشاركة هذا الأسبوع', 'نسخ الرابط', 'تم نسخ الرابط', 'تطبيقات أخرى', 'البريد الإلكتروني', 'إغلاق'],
    ro: ['Distribuie', 'Distribuie această zi', 'Distribuie această săptămână', 'Copiază linkul', 'Link copiat', 'Alte aplicații', 'E-mail', 'Închide']
  };
  var KEY = { share: 0, day: 1, week: 2, copy: 3, copied: 4, more: 5, mail: 6, close: 7 };

  function picker() { return document.getElementById('lang') || document.querySelector('select.langpick'); }
  function lang() { var s = picker(), l = (s && s.value) || document.documentElement.lang; return T[l] ? l : 'en'; }
  function t(k) { return T[lang()][KEY[k]]; }

  /* ---------- the day in the address ---------- */
  var cur = null, auto = true, todayFn = function () { return new Date().toISOString().slice(0, 10); };
  function valid(s) {
    if (!/^(19|20)\d\d-\d\d-\d\d$/.test(s || '')) return false;
    var d = new Date(s + 'T00:00:00Z');
    return !isNaN(d) && d.toISOString().slice(0, 10) === s;
  }
  function params() { try { return new URLSearchParams(location.search); } catch (e) { return null; } }
  function start(fn) {
    todayFn = fn;
    var p = params(), q = p && p.get('date'), st = null;
    try { st = history.state; } catch (e) {}
    auto = !valid(q) || !!(st && st.day === 'today');
    cur = auto ? fn() : q;
    return cur;
  }
  function write() {
    var p = params(); if (!p || !cur) return;
    p.set('date', cur);
    try {   /* the browser's own function: Analytics replaces history.replaceState and would count each change of day as a page view */
      History.prototype.replaceState.call(history, auto ? { day: 'today' } : null, '', location.pathname + '?' + p.toString() + location.hash);
    } catch (e) {}
    /* pages with one file per language: changing the language keeps the day */
    [].forEach.call(document.querySelectorAll('option[data-u]'), function (o) {
      var u = o.getAttribute('data-u'), h = u.indexOf('#'), hash = h < 0 ? '' : u.slice(h), b = (h < 0 ? u : u.slice(0, h)).split('?');
      var s = new URLSearchParams(b[1] || ''); s.set('date', cur);
      o.setAttribute('data-u', b[0] + '?' + s.toString() + hash);
    });
  }
  function sync(iso) {
    if (!valid(iso)) return;
    if (iso !== cur) { cur = iso; auto = iso === todayFn(); }
    write(); label();
  }
  function url(hash) {
    var p = new URLSearchParams(); p.set('date', cur);
    if (document.getElementById('lang')) p.set('lang', lang());
    return SITE + location.pathname + '?' + p.toString() + (hash || '');
  }

  /* ---------- the Share button and window ---------- */
  function line(d) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; }
  function letter(s) { return '<span class="ds-l" aria-hidden="true">' + s + '</span>'; }
  var ICON = line('<path d="M12 15V3.5M7.5 7.5 12 3l4.5 4.5"/><path d="M6 11H4.5v9.5h15V11H18"/>');
  var LINK = line('<path d="M10 14a4.2 4.2 0 0 0 6 0l3.2-3.2a4.2 4.2 0 0 0-6-6L12 6"/><path d="M14 10a4.2 4.2 0 0 0-6 0l-3.2 3.2a4.2 4.2 0 0 0 6 6L12 18"/>');
  var touch = !!(window.matchMedia && matchMedia('(pointer:coarse)').matches), e = encodeURIComponent;
  /* method (as in Analytics), name, icon, link; "touch" = needs the app, offered on phones and tablets only */
  var TO = [
    ['whatsapp', 'WhatsApp', line('<path d="M4 20l1.3-4A8 8 0 1 1 8.3 19L4 20Z"/><path d="M9 9.500c0 3 2.500 5.500 5.500 5.500"/>'), function (c) { return 'https://wa.me/?text=' + e(c.text + '\n' + c.url); }],
    ['telegram', 'Telegram', line('<path d="m21.500 2.500-7 19-4-8.500-8.500-4Z"/><path d="M21.500 2.500 10.500 13"/>'), function (c) { return 'https://t.me/share/url?url=' + e(c.url) + '&text=' + e(c.text); }],
    ['facebook', 'Facebook', line('<path d="M14.500 8.500H17V5h-2.500C12.500 5 11 6.500 11 8.500V11H8.500v3.500H11V21h3.500v-6.500H17l.8-3.500h-3.300V8.500Z"/>'), function (c) { return 'https://www.facebook.com/sharer/sharer.php?u=' + e(c.url); }],
    ['messenger', 'Messenger', line('<path d="M12 3.500c-5 0-8.500 3.500-8.500 8 0 2.500 1.100 4.600 3 6V21l2.800-1.600c.9.2 1.800.4 2.700.4 5 0 8.500-3.600 8.500-8.200s-3.500-8.100-8.500-8.100Z"/><path d="m7.500 13.500 3-3 3 2 3-3"/>'), function (c) { return 'fb-messenger://share/?link=' + e(c.url); }, 'touch'],
    ['x', 'X', line('<path d="M4.500 4.500 19.500 19.500M19 4.500 5 19.500"/>'), function (c) { return 'https://x.com/intent/tweet?text=' + e(c.text) + '&url=' + e(c.url); }],
    ['viber', 'Viber', letter('V'), function (c) { return 'viber://forward?text=' + e(c.text + '\n' + c.url); }],
    ['line', 'LINE', letter('L'), function (c) { return 'https://line.me/R/share?text=' + e(c.text + '\n' + c.url); }],
    ['vk', 'VK', letter('VK'), function (c) { return 'https://vk.com/share.php?url=' + e(c.url) + '&title=' + e(c.text); }],
    ['max', 'MAX', letter('M'), function (c) { return 'https://max.ru/:share?text=' + e(c.text + '\n' + c.url); }],
    ['linkedin', 'LinkedIn', letter('in'), function (c) { return 'https://www.linkedin.com/sharing/share-offsite/?url=' + e(c.url); }],
    ['sms', 'SMS', line('<path d="M4 5h16v11H10l-4 3.500V16H4Z"/>'), function (c) { return 'sms:?&body=' + e(c.text + '\n' + c.url); }, 'touch'],
    ['email', '', line('<rect x="3.500" y="5.500" width="17" height="13"/><path d="m4 6.500 8 6.500 8-6.500"/>'), function (c) { return 'mailto:?subject=' + e(c.title) + '&body=' + e(c.text + '\n' + c.url); }]
  ];
  var CSS =
    '.ds-btn{display:inline-flex!important;align-items:center;justify-content:center;gap:7px;white-space:nowrap}.ds-btn svg{width:16px;height:16px;flex:none}' +
    '.datepick .ds-btn{background:var(--gold-text,#7A5B2E);border-color:var(--gold-text,#7A5B2E);color:#fff;font-weight:600}.datepick .ds-btn:hover{background:var(--ink,#1B1917);border-color:var(--ink,#1B1917)}' +
    '.cal .bar b{flex:1}.cal .bar button.ds-btn{width:auto;padding:0 14px;font:600 .88rem/1 var(--sans)}.cal .bar button.ds-btn svg{width:18px;height:18px}' +
    '@media(max-width:700px){.cal .bar button.ds-btn{width:44px;padding:0}.cal .bar .ds-btn span{display:none}}' +
    '#dayShare{width:min(460px,calc(100vw - 24px));max-height:calc(100dvh - 24px);overflow:auto;margin:auto;padding:0;border:1px solid var(--gold,#BFA279);border-radius:0;background:var(--page,#F7F3EC);color:var(--ink,#1B1917);font:400 .95rem/1.5 var(--sans,sans-serif)}' +
    '#dayShare::backdrop{background:rgba(27,25,23,.55)}' +
    '#dayShare *{box-sizing:border-box}' +
    '#dayShare .ds-h{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;padding:18px 20px 0}' +
    '#dayShare h2{margin:0;font:500 1.4rem/1.3 var(--serif,serif);color:inherit}' +
    '#dayShare .ds-x{flex:none;width:44px;height:44px;margin:-8px -10px 0 0;border:0;background:none;color:inherit;font:400 1.3rem/1 sans-serif;cursor:pointer}[dir=rtl] #dayShare .ds-x{margin:-8px 0 0 -10px}' +
    '#dayShare .ds-t{margin:4px 20px 0;color:var(--ink-2,#5A534B);font-size:.9rem;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}' +
    '#dayShare .ds-c{display:flex;gap:8px;padding:16px 20px 4px}' +
    '#dayShare input{flex:1;min-width:0;height:46px;padding:0 12px;border:1px solid var(--hairline,#DDD3C2);border-radius:0;background:var(--raised,#fff);color:inherit;font:400 16px/1 var(--sans,sans-serif);text-overflow:ellipsis}' +
    '#dayShare .ds-cp{flex:none;max-width:60%;min-height:46px;display:inline-flex;align-items:center;gap:8px;padding:6px 14px;border:0;border-radius:0;background:var(--gold-text,#7A5B2E);color:#fff;font:600 .9rem/1.25 var(--sans,sans-serif);cursor:pointer}#dayShare .ds-cp svg{width:18px;height:18px;flex:none}' +
    '#dayShare .ds-g{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:6px;padding:12px 14px 18px}' +
    '#dayShare .ds-g>*{display:flex;flex-direction:column;align-items:center;gap:7px;padding:10px 2px;border:1px solid transparent;border-radius:0;background:none;color:inherit;text-decoration:none;text-align:center;font:500 .78rem/1.3 var(--sans,sans-serif);overflow-wrap:anywhere;cursor:pointer}' +
    '#dayShare .ds-g>*:hover{border-color:var(--gold,#BFA279);background:var(--raised,#fff)}' +
    '#dayShare .ds-i{display:grid;place-items:center;width:46px;height:46px;border:1px solid var(--gold,#BFA279);border-radius:50%;background:var(--raised,#fff);color:var(--gold-text,#7A5B2E)}#dayShare .ds-i svg{width:21px;height:21px}#dayShare .ds-l{font:700 1rem/1 var(--sans,sans-serif)}' +
    '#dayShare :focus-visible{outline:2px solid var(--gold-text,#7A5B2E);outline-offset:2px}';

  var btn = null, opt = null, dlg = null;
  function label() {
    if (!btn) return;
    btn.querySelector('span').textContent = t('share');
    btn.setAttribute('aria-label', t(opt.kind)); btn.title = t(opt.kind);
  }
  function copy(link, done) {
    function old() {
      var i = document.createElement('input'), ok = false; i.value = link; i.style.cssText = 'position:fixed;opacity:0';
      (dlg && dlg.open ? dlg : document.body).appendChild(i); i.select();
      try { ok = document.execCommand('copy'); } catch (x) {}
      i.remove(); if (ok) done();
    }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(link).then(done, old); else old();
  }
  function el(tag, cls, html) { var n = document.createElement(tag); if (cls) n.className = cls; if (html) n.innerHTML = html; return n; }
  function open() {
    var c = opt.ctx();
    if (!dlg) {
      dlg = el('dialog'); dlg.id = 'dayShare'; document.body.appendChild(dlg);
      dlg.addEventListener('click', function (x) { if (x.target === dlg) dlg.close(); });
    }
    dlg.textContent = ''; dlg.setAttribute('aria-labelledby', 'dayShareH');
    var h = el('div', 'ds-h'), h2 = el('h2'), x = el('button', 'ds-x', '<span aria-hidden="true">✕</span>');
    h2.id = 'dayShareH'; h2.textContent = t(opt.kind);
    x.type = 'button'; x.setAttribute('aria-label', t('close')); x.onclick = function () { dlg.close(); };
    h.appendChild(h2); h.appendChild(x); dlg.appendChild(h);
    var tx = el('p', 'ds-t'); tx.textContent = c.text; dlg.appendChild(tx);

    var row = el('div', 'ds-c'), inp = el('input'), cp = el('button', 'ds-cp', LINK + '<span aria-live="polite"></span>'), cl = cp.lastChild;
    inp.readOnly = true; inp.dir = 'ltr'; inp.value = c.url; inp.setAttribute('aria-label', 'URL'); inp.onfocus = function () { inp.select(); };
    cp.type = 'button'; cp.setAttribute('data-m', 'copy_link'); cl.textContent = t('copy');
    cp.onclick = function () { copy(c.url, function () { cl.textContent = t('copied'); setTimeout(function () { cl.textContent = t('copy'); }, 3000); }); };
    row.appendChild(inp); row.appendChild(cp); dlg.appendChild(row);

    var g = el('div', 'ds-g');
    TO.forEach(function (s) {
      if (s[4] === 'touch' && !touch) return;
      var a = el('a', '', '<span class="ds-i">' + s[2] + '</span>'), n = el('span');
      n.textContent = s[1] || t('mail'); a.appendChild(n);
      a.href = s[3](c); a.setAttribute('data-m', s[0]);
      if (/^https/.test(a.href)) { a.target = '_blank'; a.rel = 'noopener'; }
      g.appendChild(a);
    });
    if (navigator.share) {   /* the phone's own list: Instagram, TikTok, WeChat, Zalo, KakaoTalk and whatever else is installed */
      var m = el('button', '', '<span class="ds-i">' + ICON + '</span>'), mn = el('span');
      m.type = 'button'; mn.textContent = t('more'); m.appendChild(mn); m.setAttribute('data-m', 'native');
      m.onclick = function () { navigator.share({ title: c.title, text: c.text, url: c.url }).catch(function () {}); };
      g.appendChild(m);
    }
    dlg.appendChild(g);
    dlg.showModal(); cp.focus();
  }
  function button(node, o) {
    if (!node) return;
    btn = node; opt = o;
    var st = document.createElement('style'); st.textContent = CSS; document.head.appendChild(st);
    btn.type = 'button'; btn.classList.add('ds-btn'); btn.innerHTML = ICON + '<span></span>';
    btn.addEventListener('click', open); label();
  }
  /* the page's own language handler rewrites the address after us, so put the mark back once it is done */
  document.addEventListener('change', function (x) { if (x.target && x.target.id === 'lang') setTimeout(function () { write(); label(); }, 0); });

  return { start: start, sync: sync, url: url, button: button, copy: copy, t: t, isToday: function () { return cur === todayFn(); } };
})();
