/* orthodox.sg — small enhancements, loaded on every page.
   1) GA4 events for the actions that matter.

      PROJECT (orthodox.sg itself; "Support the project", the home page's #donate):
        donate_view > donate_click > donate_tier_select (amount, frequency = once | monthly; opens Stripe)

      PARISHES (every /parish/ page in every language, russian-orthodox-church.html, and the parish cards of the
      home page's directory). The event names are the same for all parishes; the parish is the parameter
      parish_name, always "<English name>, <city>", so all languages of a page report as one parish:
        parish_claim_click        "Claim this page"
        parish_correction_click   "Suggest a correction"
        parish_directions_click   Directions, Open in Google Maps
        parish_contact_click      phone or email (method = phone | email)
        parish_website_click      the parish's or diocese's website or timetable (destination = domain)
        parish_social_click       Facebook, Instagram, VK, Telegram, "Show Facebook posts" (destination)
        parish_video_click        Watch video, play, Watch on YouTube
        parish_photos_click       Photos, a gallery photo
        parish_page_click         a directory card's link to the parish page
        parish_support_view, parish_support_click, parish_support_amount_select (amount, purpose),
        parish_support_qr_save    giving to a parish, never to the project. Today only russian-orthodox-church.html
                                  has this section. When a claimed parish page gets one, put it in id="support" (or
                                  put data-parish-support on the link or button) and it is counted without a change here.
      Everything on a parish page also carries parish_name, "Support the project" included.

      share (method) is a day or week shared from the calendar, fasting, Liturgy or a parish's service calendar, method = copy_link, whatsapp,
      telegram, facebook ... (data-m in share-day.js); it is not a whatsapp_click or a telegram_join.
      link_location says where the link was: menu, hero, directory, footer, or the id of the section.
      Key events in GA4 (Admin > Events): donate_tier_select, whatsapp_click, parish_claim_click,
      parish_contact_click, parish_directions_click, parish_support_click, parish_support_qr_save.
      Custom dimensions (Admin > Custom definitions): parish_name, link_location.
   2) A dismissible "read in your language" bar for visitors whose browser language is not English.
   Nothing here sets cookies. The dismissal is kept for the browser session only. */
(function () {
  'use strict';
  function ev(n, p) { try { if (window.gtag) { gtag('event', n, p || {}); } } catch (e) {} }

  /* ---------- 1. key events ---------- */
  var ROC = /(^|\/)russian-orthodox-church(\.html)?$/, DORMITION = 'Church of the Dormition of the Theotokos, Singapore';
  var onRoc = ROC.test(location.pathname), onParish = /\/parish\//.test(location.pathname);

  function text(el) { return el ? String(el.textContent || '').replace(/\s+/g, ' ').trim() : ''; }
  /* "<name>, <city>": the page shows "<city>, <country in its language>", and only the country in Singapore */
  function pageParish() {
    if (onRoc) return DORMITION;
    if (!onParish) return '';
    var where = text(document.querySelector('.phx .where')), cut = where.lastIndexOf(', ');
    var city = cut > 0 ? where.slice(0, cut) : /\/singapore-/.test(location.pathname) ? 'Singapore' : '';
    return (text(document.querySelector('.phx h1')) + (city ? ', ' + city : '')).slice(0, 100);
  }
  function cardParish(card) {
    var city = text(card.querySelector('.dir-city')).replace(/\s*\(.*$/, '');
    return (text(card.querySelector('h4')) + (city ? ', ' + city : '')).slice(0, 100);
  }
  function place(a) {
    if (a.closest('.dir-card')) return 'directory';
    if (a.closest('header')) return 'menu';
    if (a.closest('footer')) return 'footer';
    if (a.closest('.phx,.hero')) return 'hero';
    var s = a.closest('section[id]');
    return s ? s.id : 'page';
  }
  function host(u) { return u.replace(/^https?:\/\/(www\.)?/, '').split(/[\/?#]/)[0]; }
  /* where a "#donate" link leads: the Singapore parish's own giving section, or the project's */
  function donateOwner(h) { return /russian-orthodox-church/.test(h) || (onRoc && h.charAt(0) === '#') ? 'parish' : 'project'; }

  function donate(h, loc) {
    var p = { link_location: loc };
    if (donateOwner(h) === 'parish') { p.parish_name = DORMITION; ev('parish_support_click', p); return; }
    if (pageParish()) p.parish_name = pageParish();
    ev('donate_click', p);
  }

  /* the calls to action of one parish; true if the click was one of them */
  function parishClick(a, h, name) {
    var p = { parish_name: name, link_location: place(a) };
    function send(n, k, v) { if (k) p[k] = v; ev(n, p); return true; }
    if (a.closest('#support,[data-parish-support]')) return send('parish_support_click');
    if (/wa\.me/.test(h) && a.closest('#give,.phx')) return send(a.closest('#give') && a.classList.contains('pri') ? 'parish_claim_click' : 'parish_correction_click');
    if (/^tel:/.test(h)) return send('parish_contact_click', 'method', 'phone');
    if (/^mailto:/.test(h)) return send('parish_contact_click', 'method', 'email');
    if (/google\.com\/maps/.test(h)) return send('parish_directions_click');
    if (h === '#video' || a.hasAttribute('data-yt') || /youtube\.com|youtu\.be/.test(h)) return send('parish_video_click');
    if (h === '#photos' || a.id === 'allph' || (a.closest('#photos') && a.hasAttribute('data-f'))) return send('parish_photos_click');
    if (a.hasAttribute('data-fb')) return send('parish_social_click', 'destination', 'facebook.com');
    if (/facebook\.com|instagram\.com|vk\.com|\/\/t\.me\//.test(h)) return send('parish_social_click', 'destination', host(h));
    if (a.closest('.dir-card') && (ROC.test(h) || /parish\//.test(h))) return send('parish_page_click');
    if (/^https?:/.test(h) && !/wikimedia\.org|creativecommons\.org|wa\.me|whatsapp\.com|calendar\.google/.test(h)
        && !a.closest('.pcred,.cred,figcaption')) return send('parish_website_click', 'destination', host(h));
    return false;
  }

  document.addEventListener('click', function (e) {
    var t = e.target; if (!t || !t.closest) return;
    var a = t.closest('a,button'); if (!a) return;
    var h = a.getAttribute('href') || '';
    if (/#donate/.test(h) || a.classList.contains('navgive')) { donate(h, place(a)); return; }
    if (a.classList.contains('tier')) {
      if (a.getAttribute('aria-disabled') === 'true') return;
      var amt = a.getAttribute('data-amt') || 'other';
      if (onRoc) ev('parish_support_amount_select', { parish_name: DORMITION, amount: amt, purpose: a.getAttribute('data-ref') || 'other' });
      else ev('donate_tier_select', { amount: amt, purpose: 'project', frequency: (document.getElementById('donMonthly') || {}).checked ? 'monthly' : 'once' });
      return;
    }
    if (a.id === 'qrSave') {
      ev('parish_support_qr_save', { parish_name: DORMITION, amount: String(a.getAttribute('download') || '').replace(/\D+/g, '') }); return;
    }
    if (a.closest('#dayShare')) { var dm = a.getAttribute('data-m'); if (dm) { var dp = { method: dm }; if (pageParish()) dp.parish_name = pageParish(); ev('share', dp); } return; }
    if (a.closest('#shareBar') || /wa\.me\/\?|\/\/t\.me\/share|sharer\.php/.test(h)) {   /* sharing a page is not contacting anyone */
      ev('share', { method: /wa\.me/.test(h) ? 'whatsapp' : /t\.me/.test(h) ? 'telegram' : /facebook/.test(h) ? 'facebook' : String(a.id || 'other').replace(/^sh/, '').toLowerCase() }); return;
    }
    if (a.closest('#donate')) {
      var di = { element: String(a.id || a.className || a.tagName).slice(0, 40) };
      if (onRoc) { di.parish_name = DORMITION; ev('parish_support_interact', di); } else ev('donate_interact', di);
      return;
    }
    var card = a.closest('.dir-card'), name = card ? cardParish(card) : pageParish();
    if (name && parishClick(a, h, name)) return;
    function gen(n, p) { p = p || {}; if (name) p.parish_name = name; ev(n, p); }
    if (/wa\.me|whatsapp\.com/.test(h)) {
      gen('whatsapp_click', { type: /chat\.whatsapp\.com/.test(h) ? 'group' : 'contact', page_type: /\/blog\//.test(location.pathname) ? 'article' : 'page' }); return;
    }
    if (/^mailto:|^tel:/.test(h)) { ev('contact_click', { method: h.slice(0, h.indexOf(':')) }); return; }
    if (/\/\/t\.me\//.test(h)) { ev('telegram_join', { destination: h.replace(/^https?:\/\//, '') }); return; }
    if (/facebook\.com|instagram\.com|youtube/.test(h)) { ev('social_click', { destination: host(h) }); return; }
    if (/google\.com\/maps/.test(h)) { ev('map_click'); return; }
    if (/calendar\.google\.com/.test(h)) { gen('calendar_subscribe_click'); return; }
  }, true);

  /* menus that are drop-down lists: the site menu on phones, and the language list of articles and parish pages */
  document.addEventListener('change', function (e) {
    var s = e.target; if (!s || !s.classList) return;
    if (s.classList.contains('navsel') && /#donate/.test(s.value)) donate(s.value, 'menu');
    else if (s.classList.contains('langpick')) ev('language_change', { language: s.value });
  }, true);

  function whenReady(fn) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fn); else fn();
  }

  whenReady(function () {
    var d = document.getElementById('donate');
    if (d && 'IntersectionObserver' in window) {
      var od = new IntersectionObserver(function (es) {
        es.forEach(function (x) { if (x.isIntersecting) {
            var by = { arrived_by: /#donate/.test(location.hash) ? 'link' : 'scroll' };
            if (onRoc) { by.parish_name = DORMITION; ev('parish_support_view', by); } else ev('donate_view', by);
            od.disconnect();
          } });
      }, { threshold: 0.3 });
      od.observe(d);
    }
    var s = document.getElementById('schedule');
    if (s && 'IntersectionObserver' in window) {
      var o = new IntersectionObserver(function (es) {
        es.forEach(function (x) { if (x.isIntersecting) { ev('schedule_view'); o.disconnect(); } });
      }, { threshold: 0.4 });
      o.observe(s);
    }
    var l = document.getElementById('lang');
    if (l) l.addEventListener('change', function () { ev('language_change', { language: l.value }); });

    /* ---------- 2. read-in-your-language bar ---------- */
    try { if (sessionStorage.getItem('langBarOff')) return; } catch (e) {}
    if (/[?&]lang=/.test(location.search)) return;
    var pref = (navigator.languages && navigator.languages[0]) || navigator.language || '';
    var low = pref.toLowerCase();
    var code = /^zh-(tw|hk|mo|hant)/.test(low) ? 'zh-hant' : low.split('-')[0];
    if (code === 'fil') code = 'tl';
    if (code === 'nb' || code === 'nn') return;
    var MSG = {
      ru: ['Читать на русском?', 'Русский'], zh: ['阅读中文版本？', '中文'], ms: ['Baca dalam Bahasa Melayu?', 'Bahasa Melayu'],
      ta: ['தமிழில் படிக்கவும்?', 'தமிழ்'], id: ['Baca dalam Bahasa Indonesia?', 'Bahasa Indonesia'],
      vi: ['Đọc bằng tiếng Việt?', 'Tiếng Việt'], th: ['อ่านเป็นภาษาไทย?', 'ไทย'], ko: ['한국어로 읽기?', '한국어'],
      ja: ['日本語で読む？', '日本語'], tl: ['Basahin sa Filipino?', 'Filipino'], es: ['¿Leer en español?', 'Español'],
      pt: ['Ler em português?', 'Português'], fr: ['Lire en français ?', 'Français'], de: ['Auf Deutsch lesen?', 'Deutsch'],
      el: ['Διαβάστε στα ελληνικά;', 'Ελληνικά'], ar: ['القراءة بالعربية؟', 'العربية'], ro: ['Citiți în română?', 'Română'],
      'zh-hant': ['閱讀繁體中文版？', '繁體中文'], hi: ['हिन्दी में पढ़ें?', 'हिन्दी'],
      my: ['မြန်မာဘာသာဖြင့် ဖတ်မလား။', 'မြန်မာ'], km: ['អានជាភាសាខ្មែរ?', 'ខ្មែរ'], lo: ['ອ່ານເປັນພາສາລາວບໍ?', 'ລາວ'], ml: ['മലയാളത്തിൽ വായിക്കണോ?', 'മലയാളം']
    };
    if (!MSG[code]) return;

    var go = null;
    var sel = document.getElementById('lang');
    var pick = document.querySelector('select.langpick');
    if (code === 'zh-hant') {                              /* no Traditional Chinese version yet: offer Simplified */
      var box = sel || pick, found = false;
      if (box) for (var k = 0; k < box.options.length; k++) if (box.options[k].value === 'zh-hant') found = true;
      if (!found) code = 'zh';
    }
    if (sel && sel.value === 'en') {                       /* app-style pages: home, calendar, fasting, liturgy */
      var has = false; for (var i = 0; i < sel.options.length; i++) if (sel.options[i].value === code) has = true;
      if (!has) return;
      go = function () { sel.value = code; sel.dispatchEvent(new Event('change', { bubbles: true })); };
    } else if (pick && !sel && /\/blog\/(?!ru\/|[a-z]{2}\/)[^\/]*$/.test(location.pathname)) {  /* English article pages */
      var url = null;
      for (var j = 0; j < pick.options.length; j++) if (pick.options[j].value === code) url = pick.options[j].getAttribute('data-u');
      if (!url) return;
      go = function () { location.href = url; };
    }
    if (!go) return;

    var bar = document.createElement('div');
    bar.setAttribute('role', 'region'); bar.setAttribute('aria-label', 'Language');
    bar.setAttribute('lang', code); if (code === 'ar') bar.setAttribute('dir', 'rtl');
    bar.style.cssText = 'position:fixed;left:0;right:0;bottom:0;z-index:9999;background:#1B1917;color:#F7F3EC;' +
      'border-top:1px solid #BFA279;padding:10px 14px;display:flex;gap:12px;align-items:center;justify-content:center;' +
      'font:15px/1.3 Inter,system-ui,sans-serif;flex-wrap:wrap';
    var txt = document.createElement('span'); txt.textContent = MSG[code][0];
    var yes = document.createElement('button'); yes.type = 'button'; yes.textContent = MSG[code][1] + ' →';
    yes.style.cssText = 'background:#BFA279;color:#1B1917;border:0;padding:8px 14px;font:600 14px Inter,system-ui,sans-serif;cursor:pointer;border-radius:0';
    var no = document.createElement('button'); no.type = 'button'; no.setAttribute('aria-label', 'Close'); no.textContent = '✕';
    no.style.cssText = 'background:none;color:#F7F3EC;border:0;font-size:18px;cursor:pointer;padding:6px 8px';
    function close() { try { sessionStorage.setItem('langBarOff', '1'); } catch (e) {} if (bar.parentNode) bar.parentNode.removeChild(bar); }
    yes.addEventListener('click', function () { ev('lang_suggest_accept', { language: code }); close(); go(); });
    no.addEventListener('click', function () { ev('lang_suggest_dismiss', { language: code }); close(); });
    bar.appendChild(txt); bar.appendChild(yes); bar.appendChild(no);
    document.body.appendChild(bar);
    ev('lang_suggest_shown', { language: code });
  });
})();
