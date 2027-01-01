#!/usr/bin/env python3
"""Search-engine housekeeping for jakmathematics.com. Usage: python3 tools/seo-build.py .

1. Builds the plain, Google-visible pages that the # routes of the app can't give Google:
   /linear-algebra, /graph-theory (from content/courses.json) and /online-maths-tutoring
   (the Teaching tab, from content/site.json -> tutoring) and /books (the Books tab, from
   content/site.json -> books, with the units and sessions of each web edition).
2. Adds the site icon, og:site_name and twitter:card tags to the <head> of every static page,
   and the "More from JAK Mathematics" link list before </body> (both idempotent).
3. Rewrites sitemap.xml: every static page, with <lastmod> from its last git commit.
4. Runs tools/book-seo.py: per-page titles, descriptions and JSON-LD in the web editions of the books.

Rerun it after changing those two courses, the tutoring text, or after any other static
page generator (tools/make-cambridge-pages.py, the 9709 topic pages) has rewritten pages.
"""
import html, json, re, subprocess, sys, datetime
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
SITE = "https://jakmathematics.com"
e = lambda s: html.escape(str(s), quote=True)
S = json.loads((ROOT / "content/site.json").read_text())
C = {c["id"]: c for c in json.loads((ROOT / "content/courses.json").read_text())["courses"]}
BOOKS = {b["id"]: b for b in S.get("books", [])}

STYLE = ("body{max-width:62rem;margin:auto;padding:1.5rem;font:1.05rem/1.6 system-ui;color:#182539}a{color:#075275}"
         "h1,h2{font-family:Georgia,serif;line-height:1.2}section{border-top:1px solid #ccd6df;padding:1rem 0}"
         ".links{padding-left:1.3rem}.links li{margin:.3rem 0}.banner{display:block;margin:1rem 0}"
         ".banner img{width:100%;height:auto;border-radius:8px;display:block}.muted{color:#5a6878}"
         ".cta{display:inline-block;background:#075275;color:#fff;padding:.55rem 1.1rem;border-radius:6px;text-decoration:none}")

PERSON = {"@type": "Person", "name": S["name"], "url": SITE + "/", "jobTitle": S["title"],
          "worksFor": {"@type": "CollegeOrUniversity", "name": S["institution"]}}

# Pages listed in the shared footer and in the sitemap, in this order.
KEY_PAGES = [
    ("/", "Home"),
    ("/9709-pure-mathematics-1", "9709 Pure Mathematics 1"),
    ("/9709-pure-mathematics-2-3", "9709 Pure Mathematics 2 & 3"),
    ("/4024-o-level-mathematics", "O Level Mathematics 4024"),
    ("/4037-o-level-additional-mathematics", "O Level Additional Mathematics 4037"),
    ("/0580-igcse-mathematics", "IGCSE Mathematics 0580"),
    ("/0607-igcse-international-mathematics", "IGCSE International Mathematics 0607"),
    ("/9th-10th-mathematics-aku-eb", "AKU-EB 9th & 10th Mathematics"),
    ("/linear-algebra", "Linear Algebra"),
    ("/graph-theory", "Graph Theory"),
    ("/group-theory", "Group Theory"),
    ("/books", "Free books"),
    ("/online-maths-tutoring", "Online maths tutoring"),
]


def head(title, desc, path, image, image_alt, ld, og_type="website"):
    url = SITE + path
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)} | JAK Mathematics</title><meta name="description" content="{e(desc)}">'
            f'<link rel="canonical" href="{url}"><meta property="og:type" content="{og_type}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{image}">'
            f'<meta property="og:image:alt" content="{e(image_alt)}">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
            f'<style>{STYLE}</style></head><body>')


def crumbs(*parts):
    items = [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p} for i, (p, n) in enumerate(parts)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def cover(c, alt=None):
    base = re.sub(r"-\d+\.(jpe?g|png|webp)$", "", c["cover"])
    return (f'<picture class="banner"><source type="image/webp" srcset="/{e(base)}-640.webp 640w, /{e(base)}-1200.webp 1200w" '
            f'sizes="(min-width: 1000px) 59rem, 94vw"><img src="/{e(c["cover"])}" alt="{e(alt or c.get("coverAlt", ""))}" '
            'width="1200" height="676" decoding="async"></picture>')


def href(u):
    return u if u.startswith("http") else "/" + u.lstrip("/")


def course_page(cid, path, title, desc, h1, intro, taught):
    c = C[cid]
    lectures = [l for l in c["lectures"] if l.get("lecture") or l.get("video") or l.get("videos") or l.get("extras")]
    parts = []
    for i, (topic) in enumerate(dict.fromkeys(l["topic"] for l in c["lectures"])):
        rows = []
        for l in [l for l in c["lectures"] if l["topic"] == topic]:
            name = f'Lecture {l["number"]}: {l["title"]}'
            name_html = f'<a href="{href(l["page"])}">{e(name)}</a>' if l.get("page") else e(name)
            links = []
            if l.get("lecture"):
                links.append(f'<a href="{e(href(l["lecture"]))}">lecture notes (PDF)</a>')
            for x in l.get("extras", []):
                links.append(f'<a href="{e(href(x["url"]))}">{e(x["label"])}</a>')
            vids = l.get("videos") or ([{"label": "video", "url": l["video"]}] if l.get("video") else [])
            for v in vids:
                links.append(f'<a href="{e(v["url"])}">{e(v["label"] if v["label"] != "video" else "video")}</a>')
            summary = f' <span class="muted">{e(l["summary"])}</span>' if l.get("summary") else ""
            rows.append(f'<li>{name_html}: {" · ".join(links) or "coming soon"}.{summary}</li>')
        parts.append(f'<section><h2>{e(topic)}</h2><ul class="links">{"".join(rows)}</ul></section>')
    tut = c.get("tutorials")
    if tut and tut.get("items"):
        rows = []
        for t in tut["items"]:
            links = []
            if t.get("homework"):
                links.append(f'<a href="{e(href(t["homework"]))}">{e(t.get("homeworkLabel") or "homework")}</a>')
            vids = t.get("videos") or ([{"label": "video solution", "url": t["video"]}] if t.get("video") else [])
            for v in vids:
                links.append(f'<a href="{e(v["url"])}">{e(v["label"])}</a>')
            label = t.get("tag") or "Tutorial"
            num = t.get("numLabel") or t["number"]
            covers = f' ({e(t["covers"])})' if t.get("covers") else ""
            rows.append(f'<li>{e(label)} {e(num)}: {e(t["title"])}{covers}: {" · ".join(links)}</li>')
        pl = f' <a href="{e(tut["playlist"])}">Watch the whole tutorial playlist on YouTube</a>.' if tut.get("playlist") else ""
        parts.append(f'<section><h2>{e(tut.get("heading") or "Tutorials")}</h2><p>{e(tut.get("summary", ""))}{pl}</p>'
                     f'<ul class="links">{"".join(rows)}</ul></section>')
    book = BOOKS.get(c.get("book"))
    if book:
        sub = f': {e(book["subtitle"])}' if book.get("subtitle") else ""
        parts.append(f'<section><h2>Course book</h2><p><a href="/{e(book["pdf"])}">{e(book["title"])}{sub}</a>, '
                     f'lecture notes by Junaid Alam Khan (free PDF).'
                     + (f' <a href="/{e(book["web"])}">Read the web edition</a>, with every session as a web page.' if book.get("web") else "")
                     + f' <a href="/books#{e(book["id"])}">All my books</a>.</p></section>')
    facts = []
    if c.get("prerequisites"):
        facts.append(f'<li>Prerequisites: {e(c["prerequisites"])}</li>')
    if c.get("textbook"):
        facts.append(f'<li>Textbook: {e(c["textbook"])}</li>')
    facts.append(f'<li>{len(lectures)} lectures, each with notes and a video</li>')
    ld = [{"@context": "https://schema.org", "@type": "LearningResource", "name": h1, "description": desc,
           "url": SITE + path, "image": f'{SITE}/{c["cover"]}', "inLanguage": "en", "educationalLevel": "Undergraduate",
           "learningResourceType": ["Lecture notes", "Video lecture"], "teaches": c["title"],
           "author": PERSON, "isAccessibleForFree": True,
           "hasPart": [{"@type": "LearningResource", "name": f'Lecture {l["number"]}: {l["title"]}',
                        **({"url": href(l["page"]) if l.get("page") else l["lecture"]} if (l.get("page") or l.get("lecture")) else {})}
                       for l in lectures]},
          crumbs(("/", "JAK Mathematics"), (path, c["title"]))]
    for p in ld[0]["hasPart"]:
        if p.get("url", "").startswith("/"):
            p["url"] = SITE + p["url"]
    body = (head(title, desc, path, c["cover"], c.get("coverAlt", ""), ld) +
            f'<nav><a href="/">JAK Mathematics</a> / Undergraduate Courses / {e(c["title"])}</nav><main><header>'
            f'<h1>{e(h1)}</h1>{cover(c)}' + "".join(f"<p>{e(p)}</p>" for p in intro) +
            f'<p class="muted">{e(taught)}</p><ul class="links">{"".join(facts)}</ul></header>' +
            "".join(parts) +
            f'<p><a href="/#course-{cid}">Open the {e(c["title"])} course page</a>, where the notes open in the site\'s PDF viewer.</p>'
            '</main></body></html>\n')
    return body


def tutoring_page():
    t = S["tutoring"]
    path = "/online-maths-tutoring"
    title = "Online Maths Tutor for O Level, IGCSE and A Level 9709"
    desc = ("Online maths lessons for Cambridge O Level 4024, IGCSE 0580 and 0607, AS & A Level 9709 and university "
            "courses with Dr. Junaid Alam Khan, Associate Professor of Mathematics at IBA Karachi.")
    static_links = {
        "#courses-cambridge": [("/4024-o-level-mathematics", "O Level 4024 past papers by topic"),
                               ("/4037-o-level-additional-mathematics", "O Level Additional Maths 4037 past papers by topic"),
                               ("/0580-igcse-mathematics", "IGCSE 0580 past papers by topic"),
                               ("/0607-igcse-international-mathematics", "IGCSE 0607 past papers by topic")],
        "#course-9709-pure-mathematics-1": [("/9709-pure-mathematics-1", "9709 Pure Mathematics 1"),
                                            ("/9709-pure-mathematics-2-3", "9709 Pure Mathematics 2 & 3")],
        "#courses-university": [("/linear-algebra", "Linear Algebra lectures"), ("/graph-theory", "Graph Theory lectures"), ("/group-theory", "Group Theory lectures")],
    }
    subject = t.get("emailSubject", "Online maths tutoring enquiry")
    mail = f'mailto:{S["email"]}?subject={subject.replace(" ", "%20")}'
    levels = "".join(
        f'<section><h2>{e(l["title"])}</h2><p class="muted">{e(l["codes"])}</p><p>{e(l["text"])}</p>' +
        (f'<p>Free practice on this site: ' + " · ".join(f'<a href="{u}">{e(n)}</a>' for u, n in static_links.get(l.get("link"), [])) + "</p>"
         if static_links.get(l.get("link")) else "") + "</section>"
        for l in t["levels"])
    approach = "".join(f'<li><strong>{e(a["title"])}.</strong> {e(a["text"])}</li>' for a in t["approach"])
    steps = "".join(f'<li><strong>{e(s["title"])}.</strong> {e(s["text"])}</li>' for s in t["steps"])
    ld = [{"@context": "https://schema.org", "@type": "Service", "name": "Online maths tutoring",
           "serviceType": "Online mathematics tutoring", "description": t["intro"], "url": SITE + path,
           "provider": {**PERSON, "email": S["email"]},
           "audience": {"@type": "EducationalAudience", "educationalRole": "student"}},
          crumbs(("/", "JAK Mathematics"), (path, "Teaching"))]
    return (head(title, desc, path, "assets/img/jak-mathematics-logo-800.png", "JAK Mathematics logo", ld) +
            '<nav><a href="/">JAK Mathematics</a> / Teaching</nav><main><header>'
            f'<h1>{e(t["heading"])}</h1><p>{e(t["intro"])}</p>'
            f'<p><a class="cta" href="{e(mail)}">Email me about lessons</a></p></header>' + levels +
            f'<section><h2>How I teach</h2><ul class="links">{approach}</ul></section>'
            f'<section><h2>How to start</h2><ol class="links">{steps}</ol>'
            f'<p>Email: <a href="{e(mail)}">{e(S["email"])}</a></p>'
            + (f'<p>WhatsApp: <a href="https://wa.me/{re.sub(r"[^0-9]", "", S["whatsappNumber"])}">{e(S["whatsappNumber"])}</a></p>' if S.get("whatsappNumber") else "")
            + '</section>'
            '<p><a href="/#teaching">Open the Teaching page on the main site</a> · <a href="/#about">About Dr. Junaid Alam Khan</a></p>'
            '</main></body></html>\n')


def books_page():
    import importlib.util
    spec = importlib.util.spec_from_file_location("book_seo", ROOT / "tools/book-seo.py")
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    books = S.get("books", [])
    path = "/books"
    names = [b["title"] for b in books]
    title = "Free " + (", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]) + " Books"
    desc = (f"Free lecture-note books by Dr. {S['name'].replace('Dr. ', '')}, IBA Karachi: " + ", ".join(names) +
            ". Read them online or download the PDF, with worked examples, exercises and answers.")
    desc = desc.replace(", " + names[-1] + ". Read", " and " + names[-1] + ". Read") if len(names) > 1 else desc
    courses = {c.get("book"): cid for cid, c in C.items() if c.get("book")}
    parts, items = [], []
    for i, b in enumerate(books):
        ld = bs.book_ld(b) if b.get("web") else {
            "@context": "https://schema.org", "@type": "Book", "name": b["title"] + (f': {b["subtitle"]}' if b.get("subtitle") else ""),
            "author": PERSON, "url": f'{SITE}/{b["pdf"]}', "image": f'{SITE}/{b["cover"]}', "inLanguage": "en",
            "description": " ".join(b["description"][:2]), "isAccessibleForFree": True, "genre": "Textbook",
            "bookFormat": "https://schema.org/EBook", "encodingFormat": "application/pdf", "educationalLevel": "Undergraduate"}
        ld = {k: v for k, v in ld.items() if k != "@context"}
        items.append({"@type": "ListItem", "position": i + 1, "item": ld})
        links = []
        if b.get("web"):
            links.append(f'<a class="cta" href="/{e(b["web"])}frontmatter">Read {e(b["title"])} online</a>')
        links.append(f'<a href="/{e(b["pdf"])}">Download the PDF</a>')
        cid = courses.get(b["id"])
        if cid and (ROOT / f"{cid}.html").exists():
            links.append(f'<a href="/{cid}">{e(C[cid]["title"])} lectures and videos</a>')
        units = ""
        if b.get("web"):
            d = ROOT / b["web"]
            rows = []
            for u in sorted(d.glob("unit-*.html"), key=lambda f: int(re.sub(r"\D", "", f.stem) or 0)):
                body = bs.main_part(u.read_text(encoding="utf-8"))
                kind, n, uhead = bs.page_info(u, b, body)
                secs = re.findall(r'<li[^>]*>\s*<a[^>]*href="(L\d+(?:-session)?)\.html"[^>]*>(.*?)</a>', body, re.S)
                sl = " · ".join(f'<a href="/{e(b["web"])}{h}">{e(re.sub(r"^\d+(\.\d+)?\s*", "", bs.text(t)))}</a>' for h, t in secs)
                rows.append(f'<li><a href="/{e(b["web"])}{u.stem}">Unit {n}: {e(uhead)}</a>: {sl}</li>')
            if rows:
                units = f'<h3>Contents of the online edition</h3><ul class="links">{"".join(rows)}</ul>'
        sub = f': {b["subtitle"]}' if b.get("subtitle") else ""
        parts.append(
            f'<section id="{e(b["id"])}"><h2>{e(b["title"] + sub)}</h2>'
            f'<img src="/{e(b["cover"])}" alt="Front cover of {e(b["title"])} by Junaid Alam Khan" width="509" height="659" '
            'loading="lazy" style="float:right;width:180px;height:auto;margin:0 0 1rem 1rem;border-radius:4px">'
            + "".join(f"<p>{e(p)}</p>" for p in b["description"]) +
            f'<p>{" · ".join(links)}</p>{units}<div style="clear:both"></div></section>')
    ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": desc, "url": SITE + path,
           "author": PERSON, "mainEntity": {"@type": "ItemList", "itemListElement": items}},
          crumbs(("/", "JAK Mathematics"), (path, "Books"))]
    first = books[0]["cover"] if books else "assets/img/jak-mathematics-logo-800.png"
    return (head(title, desc, path, first, "Front cover of " + (books[0]["title"] if books else "JAK Mathematics"), ld) +
            '<nav><a href="/">JAK Mathematics</a> / Books</nav><main><header>'
            f'<h1>Free Mathematics Books by Junaid Alam Khan</h1><p>Lecture-note books written for my courses at the '
            f'{e(S["institution"])}. Read them online or download the PDF, free of charge.</p></header>'
            + "".join(parts) +
            '<p><a href="/#books">Open the Books page on the main site</a>, where the PDFs open in the site\'s PDF viewer.</p>'
            '</main></body></html>\n')


PAGES = {
    "linear-algebra.html": lambda: course_page(
        "linear-algebra", "/linear-algebra",
        "Linear Algebra Lectures, Notes and Videos",
        "Free undergraduate linear algebra course: 28 lectures with notes and videos, from Gaussian elimination and "
        "determinants to eigenvalues, diagonalisation and Gram–Schmidt, with weekly homework and video tutorials.",
        "Linear Algebra: Lecture Notes, Videos and Tutorials",
        [C["linear-algebra"]["description"]],
        "Taught by Dr. Junaid Alam Khan, Associate Professor of Mathematics, IBA Karachi."),
    "graph-theory.html": lambda: course_page(
        "graph-theory", "/graph-theory",
        "Graph Theory Lectures and Notes (MTS-457)",
        "Free undergraduate graph theory course (IBA Karachi MTS-457): 28 lectures with notes and videos on trees, "
        "spanning trees, shortest paths, Eulerian and Hamiltonian graphs and the travelling salesman problem.",
        "Graph Theory: Lecture Notes and Videos",
        [C["graph-theory"]["description"]],
        "Taught by Dr. Junaid Alam Khan, Associate Professor of Mathematics, IBA Karachi, as MTS-457."),
    "group-theory.html": lambda: course_page(
        "group-theory", "/group-theory",
        "Group Theory Lecture Notes",
        "Free undergraduate group theory course: 28 lectures with compact notes, from symmetries and subgroups to "
        "Lagrange's theorem, quotient groups, group actions and the Fundamental Theorem of Finite Abelian Groups.",
        "Group Theory: Lecture Notes",
        [C["group-theory"]["description"]],
        "Taught by Dr. Junaid Alam Khan, Associate Professor of Mathematics, IBA Karachi."),
    "online-maths-tutoring.html": tutoring_page,
    "books.html": books_page,
}

ICONS = ('<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/png" sizes="96x96" href="/assets/img/jak-icon-96.png">'
         '<link rel="apple-touch-icon" href="/assets/img/jak-icon-180.png"><meta property="og:site_name" content="JAK Mathematics">'
         '<meta name="twitter:card" content="summary_large_image">')
MARK_HEAD = "<!--seo-head-->"
MARK_FOOT = "<!--seo-footer-->"


def footer(path):
    links = " · ".join(f'<a href="{u}">{e(n)}</a>' for u, n in KEY_PAGES if u != path)
    return (f'{MARK_FOOT}<footer><p><small>More from JAK Mathematics: {links}</small></p></footer>{MARK_FOOT}')


def static_pages():
    out = []
    for f in sorted(ROOT.glob("*.html")) + sorted((ROOT / "courses").rglob("*.html")):
        if f.name in ("404.html",) or f.name.startswith("google"):
            continue
        out.append(f)
    return out


def url_of(f):
    rel = f.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel[: -len(".html")]


def patch(f):
    s = f.read_text(encoding="utf-8")
    s = re.sub(re.escape(MARK_HEAD) + ".*?" + re.escape(MARK_HEAD), "", s, flags=re.S)
    s = s.replace("</head>", f"{MARK_HEAD}{ICONS}{MARK_HEAD}</head>", 1)
    if f.name != "index.html" or f.parent != ROOT:  # the app's home page has its own footer
        s = re.sub(re.escape(MARK_FOOT) + ".*?" + re.escape(MARK_FOOT), "", s, flags=re.S)
        s = s.replace("</body>", footer(url_of(f)) + "</body>", 1)
    f.write_text(s, encoding="utf-8")


def lastmod(f):
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", str(f)],
                             capture_output=True, text=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain", "--", str(f)],
                               capture_output=True, text=True).stdout.strip()
    except OSError:
        out, dirty = "", ""
    return datetime.date.today().isoformat() if (dirty or not out) else out


def sitemap():
    order = {u: i for i, (u, _) in enumerate(KEY_PAGES)}
    pages = sorted(static_pages(), key=lambda f: (order.get(url_of(f), 99), url_of(f)))
    # web editions of the books (PreTeXt HTML): their section pages, without knowls
    for b in S.get("books", []):
        if b.get("web"):
            d = ROOT / b["web"]
            pages += sorted(f for f in d.glob("*.html") if f.name != "index.html")
    rows = "".join(f"  <url><loc>{SITE}{url_of(f)}</loc><lastmod>{lastmod(f)}</lastmod></url>\n" for f in pages)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + rows + "</urlset>\n")
    return len(pages)


if __name__ == "__main__":
    for name, build in PAGES.items():
        (ROOT / name).write_text(build(), encoding="utf-8")
    for f in static_pages() + [ROOT / "404.html"]:
        patch(f)
    import importlib.util
    spec = importlib.util.spec_from_file_location("book_seo", ROOT / "tools/book-seo.py")
    bs = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bs)
    print("web book pages tagged:", bs.run())
    print("sitemap URLs:", sitemap())
