#!/usr/bin/env python3
"""Shared header and footer of the orthodox.sg pages:  python3 tools/shell.py

- Calendar, fasting, Liturgy, Audio Bible and the Readings carry the portal's own name (orthodox.sg) top left and in the
  footer, in all 20 languages. Only a parish's own page carries that parish's name.
- Every header and footer menu has a "Parishes" link to the directory (index.html#parishes); a menu that does not fit folds into a list.
Strings come from tools/shell_i18n.json. Running it again changes nothing. After a change run  tools/i18n.py extract / merge /
build  (hi, zh-hant are rendered from English) and  tools/parishes/build_parishes.py  (its chrome comes from the Readings).
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = json.load(open(os.path.join(ROOT, "tools", "shell_i18n.json"), encoding="utf-8"))
E = lambda s: html.escape(s, quote=False)


def const(s, name):
    """(value, start, end) of  const NAME = {json}"""
    i = s.index("const %s = " % name) + len("const %s = " % name)
    v, n = json.JSONDecoder().raw_decode(s[i:])
    return v, i, i + n


FOLD_CSS = """
/* when the menu does not fit in one line (long names, small tablets) it folds into the same list as on phones, so no link is hidden */
@media(min-width:701px){html.navfold .top .nav{display:none}
  html.navfold .top .navsel{display:block;flex:0 1 280px;margin-inline-start:auto;min-width:0;appearance:none;-webkit-appearance:none;background:var(--raised);color:var(--ink);
    border:1px solid var(--hairline);border-radius:0;font:500 .84rem/1 var(--sans);padding:9px 10px;cursor:pointer}}
"""
FOLD_JS = """  var root=document.documentElement;
  function fit(){ if(innerWidth<=700){root.classList.remove("navfold");return;} root.classList.remove("navfold"); if(nav.scrollWidth>nav.clientWidth+2) root.classList.add("navfold"); }
  fit(); addEventListener("resize",fit); addEventListener("load",fit); if(document.fonts&&document.fonts.ready) document.fonts.ready.then(fit);
  if(lang) lang.addEventListener("change",function(){ setTimeout(fit,50); });
"""
PICK = """    if(![].some.call(sel.options,function(o){return o.hasAttribute("data-c");})){
      var m=document.createElement("option"); m.value=""; m.textContent="\u2630"; m.disabled=true; sel.insertBefore(m,sel.firstChild); m.selected=true;
    }
"""


def fold(s):
    """the menu list: folds whenever the links do not fit, and shows a neutral first line when the page is not one of the links"""
    if "navfold" in s or 'id="navdropjs"' not in s:
        return s
    i = s.index('<style id="navdrop">')
    j = s.index("</style>", i)
    s = s[:j] + FOLD_CSS.lstrip("\n") + s[j:]
    i = s.index('<script id="navdropjs">')
    j = s.index("</script>", i)
    b = s[i:j]
    b = b.replace('{o.selected=true;current=o.value;}', '{o.selected=true;o.setAttribute("data-c","");current=o.value;}')
    b = b.replace("if(u && path.endsWith(u)) o.selected=true;", 'if(u && path.endsWith(u)){o.selected=true;o.setAttribute("data-c","");}')
    k = b.index("  }\n  fill();")
    b = b[:k] + PICK + b[k:]
    k = b.index("  nav.parentNode.insertBefore(sel,nav);\n") + len("  nav.parentNode.insertBefore(sel,nav);\n")
    b = b[:k] + FOLD_JS + b[k:]
    return s[:i] + b + s[j:]


def app(f):
    p = os.path.join(ROOT, f)
    s = o = open(p, encoding="utf-8").read()
    parish = f == "russian-orthodox-church.html"
    a = "data-k" if parish else "data-t"
    lang = "ru" if f == "bible.html" else "en"
    if a + '="navPar"' not in s:
        s = re.sub(r'(<a class="navgive" href="[^"]*" )', lambda m: '<a href="index.html#parishes" %s="navPar">%s</a>' % (a, S[lang]["navPar"]) + m.group(1), s, count=1)
    v, i, j = const(s, "NAV_T")
    for l in v:
        v[l]["navPar"] = S[l]["navPar"]
    s = s[:i] + json.dumps(v, ensure_ascii=False) + s[j:]
    if not parish:
        v, i, j = const(s, "BRAND_T")
        for l in v:
            v[l] = {"brandRu": "orthodox.sg", "brandEn": S[l]["pBrandS"]}
        s = s[:i] + json.dumps(v, ensure_ascii=False) + s[j:]
        s = re.sub(r'(data-t="brandRu">)[^<]*', r"\1orthodox.sg", s)
        s = re.sub(r'(data-t="brandEn">)[^<]*', lambda m: m.group(1) + S[lang]["pBrandS"], s)
        s = re.sub(r'footlink:"[^"]*"', 'footlink:"orthodox.sg →"', s)
        s = re.sub(r'("footlink":\s*)"[^"]*"', r'\1"orthodox.sg →"', s)
        s = re.sub(r'(data-t="footlink">)[^<]*', r"\1orthodox.sg →", s)
        s = s.replace('<a href="index.html">orthodox.sg</a> · <span data-t="brandRu">orthodox.sg</span> · ', '<a href="index.html">orthodox.sg</a> · ')
        s = s.replace(" Parish of the Dormition of the Mother of God, Singapore.\">", '">')
    s = fold(s)
    if s != o:
        open(p, "w", encoding="utf-8").write(s)
    return s != o


def blog(p, lang):
    t = S[lang]
    s = o = open(p, encoding="utf-8").read()
    s = re.sub(r'(<a class="brand".*?<span class="ru">)[^<]*(</span><span class="en">)[^<]*', lambda m: m.group(1) + "orthodox.sg" + m.group(2) + E(t["pBrandS"]), s, count=1, flags=re.S)
    if "#parishes" not in s[s.index('<header class="top"'):s.index("</header>", s.index('<header class="top"'))]:
        s = re.sub(r'<a class="navgive" href="([^"]*)#donate"', lambda m: '<a href="%s#parishes">%s</a>' % (m.group(1), E(t["navPar"])) + m.group(0), s, count=1)
    i = s.index("<footer>")
    j = s.index("</footer>", i)
    f = s[i:j]
    f = re.sub(r'<div class="fr">[^<]*</div>', '<div class="fr">orthodox.sg</div>', f)
    f = re.sub(r'<div class="fe">[^<]*</div>', lambda m: '<div class="fe">%s</div>' % E(t["pBrandS"]), f)
    f = re.sub(r'<div class="h">.*?</div>\n?', "", f, flags=re.S)
    if "#parishes" not in f:
        f = re.sub(r'<a href="([^"]*)#donate"', lambda m: '<a href="%s#parishes">%s</a>' % (m.group(1), E(t["navPar"])) + m.group(0), f, count=1)
    f = re.sub(r'<p class="d">.*?</p>', lambda m: '<p class="d">%s</p>' % E(t["pFootD"] + ("" if lang in ("zh", "zh-hant", "ja") else " ") + t["reading"]), f, flags=re.S)
    s = fold(s[:i] + f + s[j:])
    if s != o:
        open(p, "w", encoding="utf-8").write(s)
    return s != o


if __name__ == "__main__":
    n = sum(app(f) for f in ("calendar.html", "fasting.html", "liturgy.html", "bible.html", "russian-orthodox-church.html"))
    p = os.path.join(ROOT, "index.html")   # the portal already has its own name and link; it only needs the folding menu
    s = open(p, encoding="utf-8").read()
    if fold(s) != s:
        open(p, "w", encoding="utf-8").write(fold(s))
        n += 1
    for l in S:
        for p in glob.glob(os.path.join(ROOT, "blog", "" if l == "en" else l, "*.html")):
            n += blog(p, l)
    print("changed", n)
