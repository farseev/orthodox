#!/usr/bin/env python3
"""orthodox.sg: links between the Readings, and from the Readings to the site's tools (standard library only).

  python3 tools/crosslinks.py            rewrite "Related reading" for every Reading listed in tools/crosslinks.json,
                                         in all languages
  python3 tools/crosslinks.py --check    the same, then check every Reading dated from START on; exit code 1 on any error

tools/crosslinks.json holds {"slug": ["three", "slugs", "to-read-next"]}. A Reading that is not listed keeps the
cards it has. Card titles and texts come from the Readings index of the same language, so add the new Readings to
blog/index.html and blog/<lang>/index.html first.

What --check asks of every new Reading, in every language:
  - it is listed with three different Readings to read next
  - at least one older Reading leads to it
  - its text links to at least one of the site's tools (calendar, fasting, Divine Liturgy, Audio Bible, parishes)
  - every language has the same Related reading cards and links to the same tools as the English page
No Reading, new or old, may have a card that leads to its own page.
zh-hant and hi are rendered from English by tools/i18n.py: run its extract and build after this tool.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG = os.path.join(ROOT, "blog")
MAP = os.path.join(ROOT, "tools", "crosslinks.json")
START = "2026-12-28"                                   # earlier Readings are not checked
TOOLS = (("calendar", r"calendar\.html"), ("fasting", r"fasting\.html"), ("liturgy", r"liturgy\.html"),
         ("bible", r"bible\.html"), ("parishes", r"index\.html[^\"]*#parishes|/parish/"))
REL = re.compile(r'(<section class="rel">.*?<div class="grid">)(.*?)(</div></section>)', re.S)
CARD = re.compile(r'<a class="card" href="([a-z0-9-]+)\.html([^"]*)">(.*?)</a>', re.S)


def read(p):
    return open(p, encoding="utf-8").read()


def langs():
    return [""] + sorted(d for d in os.listdir(BLOG) if os.path.exists(os.path.join(BLOG, d, "index.html")))


def cards(lang):
    """slug -> Related reading card, made from the language's Readings index."""
    out = {}
    for slug, query, inner in CARD.findall(read(os.path.join(BLOG, lang, "index.html"))):
        inner = re.sub(r'<span class="m">.*?</span>', "", inner, flags=re.S)
        out.setdefault(slug, '<a href="%s.html%s">%s</a>' % (slug, query, inner))
    return out


def related(page):
    m = REL.search(page)
    return re.findall(r'<a href="([a-z0-9-]+)\.html', m.group(2)) if m else []


def tool_links(page):
    m = re.search(r"<article\b.*?(?=<section class=\"rel\">)", page, re.S)
    return {n for n, p in TOOLS if m and re.search(r'href="[^"]*(?:%s)' % p, m.group(0))}


def write(todo):
    errors, changed = [], 0
    for lang in langs():
        C = cards(lang)
        for slug, nxt in todo.items():
            p = os.path.join(BLOG, lang, slug + ".html")
            gone = [s for s in nxt if s not in C]
            if gone or not os.path.exists(p):
                errors.append("%s/%s: %s" % (lang or "en", slug, "no card in the index for " + ", ".join(gone) if gone else "page is missing"))
                continue
            old = read(p)
            new, n = REL.subn(lambda m: m.group(1) + "".join(C[s] for s in nxt) + m.group(3), old, count=1)
            if n != 1:
                errors.append("%s/%s: no Related reading section" % (lang or "en", slug))
            elif new != old:
                open(p, "w", encoding="utf-8", newline="").write(new)
                changed += 1
    print("%d pages changed" % changed)
    return errors


def check(todo):
    errors, date, nxt = [], {}, {}
    for f in sorted(os.listdir(BLOG)):
        if f.endswith(".html") and f != "index.html":
            t = read(os.path.join(BLOG, f))
            d = re.search(r'"datePublished":\s*"([\d-]{10})', t)
            date[f[:-5]], nxt[f[:-5]] = d.group(1) if d else "", related(t)
    new = sorted(s for s in date if date[s] >= START)
    for s in new:
        if s not in todo:
            errors.append("%s: not listed in tools/crosslinks.json" % s)
        if not any(s in nxt[o] and date[o] < date[s] and o not in same_batch(s, date) for o in nxt):
            errors.append("%s: no older Reading leads to it" % s)
        en = read(os.path.join(BLOG, s + ".html"))
        if not tool_links(en):
            errors.append("%s: the text links to none of the site's tools" % s)
        for lang in langs()[1:]:
            p = os.path.join(BLOG, lang, s + ".html")
            if not os.path.exists(p):
                errors.append("%s/%s: page is missing" % (lang, s))
                continue
            t = read(p)
            if related(t) != related(en):
                errors.append("%s/%s: Related reading differs from English" % (lang, s))
            if tool_links(t) != tool_links(en):
                errors.append("%s/%s: links to the tools differ from English (%s)" % (lang, s, ", ".join(sorted(tool_links(t) ^ tool_links(en)))))
    errors += ["%s: a Related reading card leads to its own page" % s for s in sorted(nxt) if s in nxt[s]]
    print("%d new Readings checked" % len(new))
    return errors


def same_batch(slug, date):
    """Readings of the same Monday-to-Friday batch: they do not count as older ones."""
    import datetime
    week = lambda x: datetime.date.fromisoformat(date[x]).isocalendar()[:2] if date[x] else None
    return {o for o in date if week(o) == week(slug)}


def main():
    todo = json.load(open(MAP, encoding="utf-8"))
    errors = []
    for slug, n in todo.items():
        if len(n) != 3 or len(set(n)) != 3 or slug in n:
            errors.append("%s: list three different Readings, not itself" % slug)
    errors = errors or write(todo)
    if "--check" in sys.argv and not errors:
        errors = check(todo)
    for e in errors:
        print("ERROR", e)
    print("crosslinks:", "%d errors" % len(errors) if errors else "OK")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
