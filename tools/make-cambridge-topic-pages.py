#!/usr/bin/env python3
"""Build one plain, Google-visible page per topic for the 4024, 4037, 0580 and 0607 past-paper folders,
from content/courses.json. Usage: python3 tools/make-cambridge-topic-pages.py .
Pages: /<folder-id>-<topic-slug>, e.g. /0580-igcse-mathematics-algebra-and-graphs.
Rerun after posting new 4024, 0580 or 0607 PDFs, then run tools/make-cambridge-pages.py and
tools/seo-build.py (which adds the site icon, the shared footer and the sitemap entries)."""
import html, json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
SITE = "https://jakmathematics.com"
C = {c["id"]: c for c in json.loads((ROOT / "content/courses.json").read_text())["courses"]}
e = lambda s: html.escape(str(s), quote=True)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

SETS = [
    {"parent": "4024-o-level-mathematics", "code": "4024", "level": "Cambridge O Level",
     "course": "Cambridge O Level Mathematics 4024", "short": "O Level Maths 4024",
     "years": "May/June 2020 to May/June 2026",
     "tiers": [("4024-o-level-mathematics-past-papers", "", "Papers 1 and 2")]},
    {"parent": "4037-o-level-additional-mathematics", "code": "4037", "level": "Cambridge O Level",
     "course": "Cambridge O Level Additional Mathematics 4037", "short": "O Level Additional Maths 4037",
     "years": "May/June 2020 to May/June 2026",
     "tiers": [("4037-o-level-additional-mathematics-past-papers", "", "Papers 1 and 2")]},
    {"parent": "0580-igcse-mathematics", "code": "0580", "level": "Cambridge IGCSE",
     "course": "Cambridge IGCSE Mathematics 0580", "short": "IGCSE Maths 0580",
     "years": "February/March 2020 to May/June 2026",
     "tiers": [("0580-igcse-mathematics-core-past-papers", "Core", "Papers 1 and 3"),
               ("0580-igcse-mathematics-past-papers", "Extended", "Papers 2 and 4")]},
    {"parent": "0607-igcse-international-mathematics", "code": "0607", "level": "Cambridge IGCSE",
     "course": "Cambridge IGCSE International Mathematics 0607", "short": "IGCSE 0607 International Maths",
     "years": "May/June 2020 to March 2026",
     "tiers": [("0607-igcse-international-mathematics-core-past-papers", "Core", "Papers 1 and 3"),
               ("0607-igcse-international-mathematics-past-papers", "Extended", "Papers 2 and 4")]},
]

STYLE = ("body{max-width:62rem;margin:auto;padding:1.5rem;font:1.05rem/1.6 system-ui;color:#182539}a{color:#075275}"
         "h1,h2{font-family:Georgia,serif;line-height:1.2}section{border-top:1px solid #ccd6df;padding:1rem 0}"
         ".links{padding-left:1.3rem}.links li{margin:.25rem 0}h3{font-size:1.02rem;margin:1.1rem 0 .2rem}"
         ".next{display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap}.muted{color:#5a6878}"
         ".banner{display:block;margin:1rem 0}.banner img{width:100%;height:auto;border-radius:8px;display:block}")


def picture(img, alt):
    base = re.sub(r"-1200\.jpe?g$", "", img)
    return (f'<picture class="banner"><source type="image/webp" srcset="/{e(base)}-640.webp 640w, /{e(base)}-1200.webp 1200w" '
            f'sizes="(min-width: 1000px) 59rem, 94vw"><img src="/{e(img)}" alt="{e(alt)}" width="1200" height="676" decoding="async"></picture>')


def tier_count(rows):
    for l in rows:
        m = re.match(r"All (\d+) ", l.get("summary", ""))
        if m:
            return int(m.group(1))
    n = 0
    for l in rows:
        if l["title"].startswith("Mixed questions"):
            continue
        m = re.match(r"(\d+) ", l.get("summary", ""))
        n += int(m.group(1)) if m else 0
    return n


def page_path(st, unit_name):
    return f"/{st['parent']}-{slug(unit_name)}"


def build_set(st):
    first = C[st["tiers"][0][0]]
    units = first["units"]
    paths = [page_path(st, u["name"]) for u in units]
    made = []
    for i, u0 in enumerate(units):
        name = u0["name"]
        tiers = []
        for cid, tier, papers in st["tiers"]:
            u = C[cid]["units"][i]
            assert u["name"] == name, (cid, u["name"], name)
            rows = [l for l in C[cid]["lectures"] if l["topic"] == name and l.get("extras")]
            tiers.append((cid, tier, papers, u, rows))
        if not any(r for *_, r in tiers):
            continue
        path = paths[i]
        url = SITE + path
        counts = [(t, tier_count(r)) for _, t, _, _, r in tiers if r]
        tier_names = " and ".join(t for t, _ in counts if t)
        if len(st["tiers"]) > 1:
            title = f"{st['code']} {name} Past Papers (Core & Extended) with Solutions"
            cnt = " and ".join(f"{n} {t}" for t, n in counts if n)
            desc = (f"{st['course']} {name.lower()} past-paper questions sorted by subtopic: {cnt} questions "
                    "from 2020 to 2026, with worked solutions.")
            h1 = f"{st['course']}: {name} Past Papers by Subtopic ({tier_names})"
        else:
            title = f"{st['code']} {name} Past Papers, Answers and Solutions"
            n = counts[0][1]
            desc = (f"{st['course']} {name.lower()} past-paper questions from 2020 to 2026: "
                    f"{n} Paper 1 and Paper 2 questions in one booklet, with an answer key and worked solutions.")
            h1 = f"{st['course']}: {name} Past Papers with Answers and Worked Solutions"
        topic_label = u0.get("label", f"Topic {i + 1}")
        banner_unit = tiers[-1][3]
        if len(st["tiers"]) > 1:  # the topic banners name one tier, so a page for both tiers uses the folder banner
            banner_unit = {"cover": C[st["parent"]]["cover"], "coverAlt": C[st["parent"]].get("coverAlt", "")}
        intro = [f"{name} is {topic_label} of the {st['course']} syllabus. {tiers[-1][3]['summary']}",
                 f"This page collects my past-paper booklets for {name.lower()}: the real exam questions from {st['years']}, "
                 "sorted by subtopic, each with worked solutions written the way the mark scheme gives the marks."]
        secs, parts = [], []
        for cid, tier, papers, u, rows in tiers:
            head = f"{tier} ({papers})" if tier else f"{topic_label}: {name} ({papers})"
            body = [f'<section id="{slug(tier or "booklets")}"><h2>{e(head)}</h2>']
            if tier:
                body.append(f"<p>{e(u['summary'])}</p>")
            if not rows:
                body.append('<p class="muted">Coming soon: these past papers are not posted yet.</p>')
            for l in rows:
                links = "".join(f'<li><a href="/{e(x["url"])}">{e(x["label"])}</a></li>' for x in l["extras"])
                body.append(f'<h3>{e(l["title"])}</h3><p>{e(l.get("summary", ""))}</p><ul class="links">{links}</ul>')
                parts.append({"@type": "LearningResource", "name": f"{st['code']} {tier + ' ' if tier else ''}{l['title']}",
                              "url": SITE + "/" + l["extras"][0]["url"]})
            body.append(f'<p><a href="/#course-{cid}">Open the {e(tier or "")}{" " if tier else ""}topic folders on the course page</a></p></section>')
            secs.append("".join(body))
        prev_ = f'<a href="{paths[i-1]}">← {e(units[i-1]["label"])}: {e(units[i-1]["name"])}</a>' if i > 0 else f'<a href="/{st["parent"]}">← All {st["code"]} topics</a>'
        next_ = f'<a href="{paths[i+1]}">{e(units[i+1]["label"])}: {e(units[i+1]["name"])} →</a>' if i + 1 < len(units) else f'<a href="/{st["parent"]}">All {st["code"]} topics →</a>'
        ld = [{"@context": "https://schema.org", "@type": "LearningResource", "name": h1, "description": desc, "url": url,
               "image": f"{SITE}/{banner_unit['cover']}", "inLanguage": "en", "educationalLevel": st["level"],
               "learningResourceType": ["Past-paper questions", "Worked solutions"], "teaches": f"{name}: {u0['summary']}",
               "isPartOf": {"@type": "Course", "name": st["course"], "url": f"{SITE}/{st['parent']}"},
               "author": {"@type": "Person", "name": "Dr. Junaid Alam Khan", "url": f"{SITE}/"},
               "isAccessibleForFree": True, "hasPart": parts},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "JAK Mathematics", "item": f"{SITE}/"},
                  {"@type": "ListItem", "position": 2, "name": C[st["parent"]]["title"], "item": f"{SITE}/{st['parent']}"},
                  {"@type": "ListItem", "position": 3, "name": name, "item": url}]}]
        out = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(title)} | JAK Mathematics</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">'
            f'<meta property="og:type" content="article"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">'
            f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/{banner_unit["cover"]}">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script><style>{STYLE}</style></head><body>'
            f'<nav><a href="/">JAK Mathematics</a> / <a href="/{st["parent"]}">{e(C[st["parent"]]["title"])}</a> / {e(name)}</nav>'
            f'<main><header><h1>{e(h1)}</h1>{picture(banner_unit["cover"], banner_unit.get("coverAlt", ""))}'
            + "".join(f"<p>{e(p)}</p>" for p in intro) + "</header>"
            + "".join(secs)
            + '<section><h2>How to use these booklets</h2><p>Try the questions on one subtopic under exam conditions first. '
              'Check your answers, then read the worked solution for every question where you lost marks, and come back to those questions a week later.</p></section>'
            + f'<section class="next">{prev_}{next_}</section>'
            + f'<p><a href="/{st["parent"]}">All {e(st["short"])} topics</a> · <a href="/online-maths-tutoring">Online maths tutoring</a></p>'
            + '<p><small>Worked solutions by Dr. Junaid Alam Khan, <a href="https://jakmathematics.com/">jakmathematics.com</a>. '
              'Past-paper questions © Cambridge University Press &amp; Assessment, reproduced for teaching.</small></p></main></body></html>\n')
        (ROOT / f"{path[1:]}.html").write_text(out, encoding="utf-8")
        made.append((path, len(title) + 18, len(desc)))
    return made


if __name__ == "__main__":
    for st in SETS:
        for m in build_set(st):
            print(*m)
