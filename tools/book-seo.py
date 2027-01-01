#!/usr/bin/env python3
"""Search-engine tags for the PreTeXt web editions of the books. Usage: python3 tools/book-seo.py .

PreTeXt gives every page of a web book the same og:title and description and a bare <title>
("Elementary Properties and First Proofs"), with no meta description. For every book in
content/site.json -> books that has a `web` folder, this rewrites the <head> of each page:

- <title>: "<session title> – <Book>, Session N | JAK Mathematics" (units, front page, preface
  and other pages get their own pattern);
- meta description: the session's first learning objective without formulas, else a summary;
- og:title / og:description / twitter tags per page, og:url, og:image (the book cover),
  og:site_name, author, site icons;
- JSON-LD: a Book on the front page, a Chapter (part of the Book) on session and unit pages.

Idempotent: the added block sits between <!--book-seo--> markers and the title/og tags are
recomputed from the page body each run. tools/seo-build.py runs it, so rerunning seo-build.py
after replacing a web book folder is enough. Knowls and index.html (a redirect) are skipped.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SITE = "https://jakmathematics.com"
e = lambda s: html.escape(str(s), quote=True)
S = json.loads((ROOT / "content/site.json").read_text())
MARK = "<!--book-seo-->"
PERSON = {"@type": "Person", "name": S["name"], "url": SITE + "/", "jobTitle": S["title"],
          "worksFor": {"@type": "CollegeOrUniversity", "name": S["institution"]}}
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" '
         'href="/assets/img/jak-icon-96.png"><link rel="apple-touch-icon" href="/assets/img/jak-icon-180.png">')


def text(fragment):
    t = re.sub(r'<div class="autopermalink".*?</div>', " ", fragment, flags=re.S)
    t = re.sub(r"</?(div|p|li|ol|ul|h\d|br|td|tr|article|section)\b[^>]*>", " ", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def clip(s, n=158):
    if len(s) <= n:
        return s
    s = s[:n].rsplit(" ", 1)[0].rstrip(",;:–-")
    return s + "…"


def main_part(s):
    m = re.search(r"<main\b.*?</main>", s, re.S)
    return m.group(0) if m else ""


def objective(body):
    m = re.search(r'<article class="objectives.*?</article>', body, re.S)
    for li in re.findall(r"<li\b.*?</li>", m.group(0), re.S) if m else []:
        if "process-math" in li or "\\(" in li:
            continue
        t = text(li)
        if len(t) > 30:
            return t
    m = re.search(r'<div class="para"[^>]*>\s*<em class="alert">Where this lecture fits\.</em>(.*?)<div class="autopermalink"', body, re.S)
    if m and "process-math" not in m.group(1):
        return text(m.group(1))
    return ""


def page_info(p, book, body):
    """(kind, number, heading) for a web book page."""
    h = re.search(r'<h[12] class="heading[^"]*"[^>]*>(.*?)</h[12]>', body, re.S)
    head = text(h.group(1)) if h else ""
    w = head.split()
    if w and len(w) % 2 == 0 and w[: len(w) // 2] == w[len(w) // 2:]:  # "Preface Preface" (type + title)
        head = " ".join(w[: len(w) // 2])
    m = re.match(r"L(\d+)(-session)?$", p.stem)
    if m:
        return "session", int(m.group(1)), re.sub(r"^(Section|Chapter)\s+[\d.]+\s*", "", head)
    m = re.match(r"unit-(\d+)$", p.stem)
    if m:
        for _ in range(3):  # "Part II Unit II. Title", "Chapter 2 Title"
            head = re.sub(r"^(Chapter|Part|Unit)\s+[\dIVXLC]+\.?\s*", "", head)
        return "unit", int(m.group(1)), head
    if p.stem == "frontmatter":
        return "front", None, book["title"]
    return "other", None, head


def ld_script(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def patch(p, book, base, book_ld):
    s = p.read_text(encoding="utf-8")
    s = re.sub(re.escape(MARK) + ".*?" + re.escape(MARK) + "\n?", "", s, flags=re.S)
    body = main_part(s)
    kind, num, heading = page_info(p, book, body)
    old_title = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).strip()
    B, sub = book["title"], book.get("subtitle", "")
    url = f"{SITE}/{base}{p.stem}"
    if kind == "session":
        word = "Session" if p.stem.endswith("-session") else "Lecture"
        title = f"{heading} – {B}, {word} {num}"
        obj = objective(body)
        desc = (f"{B}, {word} {num}: {heading}. {obj}" if obj else
                f"{B}, {word} {num}: {heading}. Learning objectives, theorems with proofs, worked examples, "
                "exercises and answers. Free online lecture notes.")
    elif kind == "unit":
        secs = [re.sub(r"^\d+(\.\d+)?\s*", "", text(x)) for x in
                re.findall(r'<li[^>]*>\s*<a[^>]*href="L\d+(?:-session)?\.html"[^>]*>(.*?)</a>', body, re.S)]
        title = f"Unit {num}: {heading} – {B}"
        desc = f"Unit {num} of {B} by {S['name']}: " + ("; ".join(secs) if secs else heading) + "."
    elif kind == "front":
        title = f"{B} – Free Online Textbook by {S['name'].replace('Dr. ', '')}"
        desc = (f"{B}: {sub}. Free online textbook by {S['name']} (IBA Karachi): " if sub else
                f"{B}. Free online textbook by {S['name']} (IBA Karachi): ") + book["description"][0]
    else:
        name = heading or old_title
        title = f"{name} – {B}"
        desc = f"{name} of {B}: {sub}, free online lecture-note book by {S['name']}."
    desc = clip(desc)
    full_title = f"{title} | JAK Mathematics" if len(title) <= 52 else title
    s = re.sub(r"<title>.*?</title>", f"<title>{e(full_title)}</title>", s, count=1, flags=re.S)
    for prop in ("og:title", "og:description"):
        s = re.sub(rf'<meta property="{prop}"[^>]*>\n?', "", s)
    for name in ("twitter:title", "twitter:description", "twitter:card"):
        s = re.sub(rf'<meta name="{name}"[^>]*>\n?', "", s)
    s = re.sub(r'<meta name="Keywords" content="Authored in PreTeXt">\n?', "", s)
    ld = []
    if kind == "front":
        ld = [book_ld]
    elif kind in ("session", "unit"):
        ld = [{"@context": "https://schema.org", "@type": "Chapter", "name": heading,
               "headline": title, "url": url, "author": PERSON, "inLanguage": "en", "isAccessibleForFree": True,
               **({"position": num} if num else {}),
               "isPartOf": {"@type": "Book", "name": f"{B}: {sub}" if sub else B, "url": book_ld["url"]}}]
    block = (f'{MARK}<meta name="description" content="{e(desc)}"><meta name="author" content="{e(S["name"])}">'
             f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
             f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{e(book["cover"])}">'
             f'<meta property="og:image:alt" content="Cover of {e(B)} by {e(S["name"])}">'
             f'<meta property="og:site_name" content="JAK Mathematics"><meta name="twitter:card" content="summary">'
             f'<meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">'
             + ICONS + "".join(ld_script(x) for x in ld) + f"{MARK}\n")
    s = re.sub(r"(<head\b[^>]*>\n?)", lambda m: m.group(1) + block, s, count=1)
    p.write_text(s, encoding="utf-8")
    return kind


def book_ld(book):
    """schema.org Book for a book with a web edition."""
    base = book["web"].strip("/") + "/"
    d = ROOT / base
    front = f"{SITE}/{base}frontmatter"
    book_ld = {"@context": "https://schema.org", "@type": "Book",
               "name": f'{book["title"]}: {book["subtitle"]}' if book.get("subtitle") else book["title"],
               "alternateName": book["title"], "author": PERSON, "url": front, "image": f'{SITE}/{book["cover"]}',
               "description": " ".join(book["description"][:2]), "inLanguage": "en", "isAccessibleForFree": True,
               "bookFormat": "https://schema.org/EBook", "genre": "Textbook", "educationalLevel": "Undergraduate",
               "publisher": {"@type": "Organization", "name": "JAK Mathematics", "url": SITE + "/"},
               "workExample": [{"@type": "Book", "bookFormat": "https://schema.org/EBook", "url": front},
                               {"@type": "Book", "bookFormat": "https://schema.org/EBook", "encodingFormat": "application/pdf",
                                "url": f'{SITE}/{book["pdf"]}'}]}
    colophon = " ".join(f.read_text(encoding="utf-8") for f in d.glob("*.html") if "colophon" in f.name or f.name == "frontmatter-3.html")
    if "creativecommons.org/licenses/by/4.0" in colophon or "CC BY 4.0" in colophon:
        book_ld["license"] = "https://creativecommons.org/licenses/by/4.0/"
    return book_ld


def run():
    n = 0
    for book in S.get("books", []):
        if not book.get("web"):
            continue
        base = book["web"].strip("/") + "/"
        d = ROOT / base
        book_ld_ = book_ld(book)
        for p in sorted(d.glob("*.html")):
            if p.name == "index.html":
                continue
            patch(p, book, base, book_ld_)
            n += 1
    return n


if __name__ == "__main__":
    print("web book pages tagged:", run())
