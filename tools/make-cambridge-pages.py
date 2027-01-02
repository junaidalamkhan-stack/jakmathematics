#!/usr/bin/env python3
"""Build static, Google-visible pages for the 4024, 4037, 0580 and 0607 past-paper folders
from content/courses.json. Usage: make_cambridge_pages.py <repo root>. Rerun after
posting new topics so the static pages stay in step with the course folders."""
import json, re, sys, html
from pathlib import Path

ROOT = Path(sys.argv[1])
SITE = "https://jakmathematics.com"
courses = {c["id"]: c for c in json.loads((ROOT / "content/courses.json").read_text())["courses"]}

PAGES = [
    {
        "parent": "4024-o-level-mathematics",
        "child": "4024-o-level-mathematics-past-papers",
        "title": "O Level Maths 4024 Past Papers by Topic, with Solutions",
        "h1": "Cambridge O Level Mathematics 4024: Topic-wise Past Papers with Answers and Worked Solutions",
        "level": "Cambridge O Level",
        "intro": [
            "These are Cambridge O Level Mathematics (Syllabus D) 4024 past-paper questions, sorted by the nine topics of the 2025–2027 syllabus. They come from every Paper 1 and Paper 2 question paper from May/June 2020 to May/June 2026. Paper 1 is the non-calculator paper; a calculator is allowed in Paper 2.",
            "Each topic has three PDFs: the questions, a short answer key to check your work, and full worked solutions. Try a question first, check the answer, then read the worked solution for any question you got wrong.",
        ],
        "workbook": "4024-o-level-mathematics-workbook",
        "see_also": [("/0580-igcse-mathematics", "Cambridge IGCSE Mathematics 0580: topic-wise past papers"),
                     ("/9709-pure-mathematics-1", "Cambridge 9709 Pure Mathematics 1: worked solutions and past papers")],
    },
    {
        "parent": "4037-o-level-additional-mathematics",
        "child": "4037-o-level-additional-mathematics-past-papers",
        "title": "O Level Additional Maths 4037 Past Papers and Workbooks",
        "h1": "Cambridge O Level Additional Mathematics 4037: Topic-wise Past Papers with Answers and Worked Solutions",
        "level": "Cambridge O Level",
        "intro": [
            "These are Cambridge O Level Additional Mathematics 4037 past-paper questions, sorted by the fourteen topics of the 2025–2027 syllabus. They come from every Paper 1 and Paper 2 question paper, all variants, from May/June 2020 to May/June 2026. From 2025 Paper 1 is a non-calculator paper; a calculator is allowed in Paper 2.",
            "Each topic has three PDFs: the questions, a short answer key to check your work, and full worked solutions. Try a question first, check the answer, then read the worked solution for any question you got wrong.",
        ],
        "workbook": "4037-o-level-additional-mathematics-workbook",
        "see_also": [("/4024-o-level-mathematics", "Cambridge O Level Mathematics 4024: topic-wise past papers"),
                     ("/9709-pure-mathematics-1", "Cambridge 9709 Pure Mathematics 1: worked solutions and past papers")],
    },
    {
        "parent": "0580-igcse-mathematics",
        "child": ["0580-igcse-mathematics-core-past-papers", "0580-igcse-mathematics-past-papers"],
        "title": "IGCSE Maths 0580 Past Papers by Topic, with Solutions",
        "h1": "Cambridge IGCSE Mathematics 0580: Topic-wise Past Papers with Answers and Worked Solutions",
        "level": "Cambridge IGCSE",
        "intro": [
            "These are Cambridge IGCSE Mathematics 0580 past-paper questions, Core (Papers 1 and 3) and Extended (Papers 2 and 4), sorted by the topics and subtopics of the 2025–2027 syllabus. They come from the question papers from February/March 2020 to May/June 2026.",
            "Each subtopic has three PDFs: the questions, a short answer key, and full worked solutions marked the way the mark scheme marks them. Try a question first, check the answer, then read the worked solution for any question you got wrong.",
        ],
        "workbook": ["0580-igcse-mathematics-core-workbook", "0580-igcse-mathematics-extended-workbook"],
        "see_also": [("/0607-igcse-international-mathematics", "Cambridge IGCSE International Mathematics 0607: Core and Extended topic-wise past papers"),
                     ("/4024-o-level-mathematics", "Cambridge O Level Mathematics 4024: topic-wise past papers")],
    },
    {
        "parent": "0607-igcse-international-mathematics",
        "child": ["0607-igcse-international-mathematics-core-past-papers", "0607-igcse-international-mathematics-past-papers"],
        "title": "IGCSE 0607 International Maths Past Papers by Topic",
        "h1": "Cambridge IGCSE International Mathematics 0607: Core and Extended Topic-wise Past Papers with Worked Solutions",
        "level": "Cambridge IGCSE",
        "intro": [
            "These are Cambridge IGCSE International Mathematics 0607 past-paper questions, Core (Papers 1 and 3) and Extended (Papers 2 and 4), sorted by the ten topics of the 2025–2027 syllabus. They come from every question paper from May/June 2020 to March 2026. Papers 1 and 2 are non-calculator papers; a graphic display calculator is allowed in Papers 3 and 4.",
            "Each subtopic has the questions and full worked solutions marked the way the mark scheme marks them. Try a question first, then check your working against the solution.",
        ],
        "workbook": ["0607-igcse-international-mathematics-core-workbook", "0607-igcse-international-mathematics-extended-workbook"],
        "see_also": [("/0580-igcse-mathematics", "Cambridge IGCSE Mathematics 0580: topic-wise past papers"),
                     ("/9709-pure-mathematics-1", "Cambridge 9709 Pure Mathematics 1: worked solutions and past papers")],
    },
]

e = lambda s: html.escape(s, quote=True)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
STYLE = ("body{max-width:62rem;margin:auto;padding:1.5rem;font:1.05rem/1.6 system-ui;color:#182539}a{color:#075275}"
         "h1,h2{font-family:Georgia,serif;line-height:1.2}header img{max-width:34rem;width:100%;height:auto}"
         "section{border-top:1px solid #ccd6df;padding:1rem 0}ul{display:flex;flex-wrap:wrap;gap:.5rem 1.6rem;padding-left:1.3rem}"
         "h3{font-size:1rem;margin-bottom:.2rem}.toc{columns:2 16rem}.soon{color:#5a6878}")

def build(p):
    kids = p["child"] if isinstance(p["child"], list) else [p["child"]]
    parent, child = courses[p["parent"]], courses[kids[0]]
    multi = len(kids) > 1
    url = f"{SITE}/{p['parent']}"
    desc = parent["summary"] if multi else child["summary"]
    folder = f"/#course-{parent['id'] if multi else child['id']}"
    toc, secs, parts = [], [], []
    posted_units = 0
    units = [(courses[k], u) for k in kids for u in courses[k]["units"]]
    for kc, u in units:
        rows = kc["lectures"]
        tier = kc["folderLabel"].split(":")[0] if multi else ""
        uid = slug(f"{tier} {u['label']} {u['name']}")
        name = f"{tier} {u['label']}: {u['name']}".strip()
        toc.append(f'<li><a href="#{uid}">{e(name)}</a></li>')
        urows = [l for l in rows if l["topic"] == u["name"] and l.get("extras")]
        body = [f'<section id="{uid}"><h2>{e(name)}</h2><p>{e(u["summary"])}</p>']
        tp = f"{p['parent']}-{slug(u['name'])}"
        if (ROOT / f"{tp}.html").exists():
            body.append(f'<p><a href="/{tp}">{e(u["name"])} topic page: every subtopic booklet{" for Core and Extended" if multi else ""} on one page →</a></p>')
        if urows:
            posted_units += 1
            for l in urows:
                links = "".join(f'<li><a href="/{e(x["url"])}">{e(x["label"])}</a></li>' for x in l["extras"])
                title = l["title"] if l.get("tag") or l["title"] != u["name"] else ""
                if title:
                    body.append(f"<h3>{e(title)}</h3>")
                body.append(f"<p>{e(l['summary'])}</p><ul>{links}</ul>")
            parts.append({"@type": "LearningResource", "name": name, "description": u["summary"], "url": f"{url}#{uid}"})
        else:
            body.append('<p class="soon">Coming soon: the past papers for this topic are not posted yet.</p>')
        body.append("</section>")
        secs.append("".join(body))
    ld = [{
        "@context": "https://schema.org", "@type": "LearningResource",
        "name": p["h1"], "description": desc, "url": url, "inLanguage": "en",
        "educationalLevel": p["level"],
        "learningResourceType": ["Past-paper questions", "Worked solutions"],
        "author": {"@type": "Person", "name": "Dr. Junaid Alam Khan", "url": f"{SITE}/"},
        "isAccessibleForFree": True, "hasPart": parts,
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "JAK Mathematics", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Cambridge O & A Level", "item": f"{SITE}/#courses-cambridge"},
            {"@type": "ListItem", "position": 3, "name": parent["title"], "item": url}]}]
    wbs = p.get("workbook") or []
    for wid in (wbs if isinstance(wbs, list) else [wbs]):
        wb = courses[wid]
        tier = wb["folderLabel"].split(":")[0] if isinstance(wbs, list) else ""
        items = "".join(f'<li><a href="/{e(l["extras"][0]["url"])}">{e(("Complete workbook, topics " + l["numLabel"]) if l["number"] == 0 else ("Workbook " + str(l["number"]) + ": " + l["title"] + " (" + ("topic " if l.get("tag") else "topics ") + l["numLabel"] + ")"))}</a></li>' for l in wb["lectures"])
        sid = slug(f"{tier} student workbook")
        secs.append(f'<section id="{sid}"><h2>{e((tier + " student workbook").strip().capitalize())}</h2><p>{e(wb["summary"])} Free PDFs by Dr. Junaid Alam Khan, also on the <a href="/#course-{wb["id"]}">{e(wb["title"])}</a> course page.</p><ul>{items}</ul></section>')
    cover = parent["cover"] if multi else child["cover"]
    title = f"{p['title']} | JAK Mathematics"
    intro = "".join(f"<p>{e(t)}</p>" for t in p["intro"])
    count = f"Topics posted so far: {posted_units} of {len(units)}."
    also = " · ".join(f'<a href="{h}">{e(t)}</a>' for h, t in p["see_also"])
    out = (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{e(title)}</title><meta name=\"description\" content=\"{e(desc)}\"><link rel=\"canonical\" href=\"{url}\">"
        f'<meta property="og:type" content="website"><meta property="og:title" content="{e(p["title"])}">'
        f'<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">'
        f'<meta property="og:image" content="{SITE}/{cover}">'
        f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><style>{STYLE}</style></head><body>'
        f'<nav><a href="/">JAK Mathematics</a> / <a href="/#courses-cambridge">Cambridge O &amp; A Level</a> / {e(parent["title"])}</nav>'
        f"<main><header><h1>{e(p['h1'])}</h1>{intro}"
        f'<p>{e(count)} You can also browse them as topic folders on the <a href="{folder}">{e(parent["title"] if multi else child["title"])}</a> course page.</p>'
        f'<img src="/{cover}" alt="{e((parent if multi else child)["coverAlt"])}" width="1200" height="675" loading="lazy"></header>'
        f'<section><h2>Topics</h2><ol class="links toc">{"".join(toc)}</ol></section>'
        f'{"".join(secs)}<p>Also available: {also}.</p></main></body></html>\n'
    )
    (ROOT / f"{p['parent']}.html").write_text(out)
    print(p["parent"], len(title), "chars title;", posted_units, "posted units")

for p in PAGES:
    build(p)
