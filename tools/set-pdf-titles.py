# Set search-friendly PDF Title metadata from content/courses.json (incremental update; pages untouched).
# Usage: python3 -I tools/set-pdf-titles.py . [--apply] [materials folder prefix ...]
# Covers the 9709, 4024 and 0607 folders (0580 PDFs already carry good titles). Rerun with --apply after posting new PDFs there.
import sys, json, re, glob, os
from pypdf import PdfReader, PdfWriter
R = sys.argv[1]; APPLY = "--apply" in sys.argv
FILT = [a for a in sys.argv[2:] if not a.startswith("--")]
C = {c["id"]: c for c in json.load(open(os.path.join(R, "content/courses.json")))["courses"]}
want = {}

def files_of(l):
    out = []
    if l.get("lecture", "").startswith("materials/"): out.append(("", l["lecture"]))
    for x in l.get("extras") or []:
        if x["url"].startswith("materials/"): out.append((x["label"], x["url"]))
    return out

def kind_from(path, solutions_word):
    n = path.lower()
    if n.endswith("answers.pdf"): return "answer key"
    if n.endswith("solutions.pdf"): return solutions_word
    return "past-paper questions"

# 9709 coursebook solutions: from the PDF's own title.
for cid, pre in [("9709-pure-mathematics-1-solutions", "9709 Pure Maths 1"), ("9709-pure-mathematics-2-3-solutions", "9709 Pure Maths 2 & 3")]:
    for l in C[cid]["lectures"]:
        for _, u in files_of(l):
            t = str(PdfReader(os.path.join(R, u)).metadata.get("/Title", ""))
            core = re.sub(r"\s*-\s*full worked solutions\s*$", "", t).replace("mathrm", "")
            core = re.sub(r"^9709 Pure Maths [^,]+, ", "", core)
            core = re.sub(r" \(worked solutions\) \| JAK Mathematics$", "", core)
            if not core: core = l["title"]
            want[u] = f"{pre}, {core} (worked solutions) | JAK Mathematics"

# 9709 past papers
for cid, pre, yrs in [("9709-pure-mathematics-1-past-papers", "9709 Pure Maths 1", "2018-2026"), ("9709-pure-mathematics-2-3-past-papers", "9709 Pure Maths 2 & 3", "2018-2026")]:
    for l in C[cid]["lectures"]:
        papers = "Paper 1" if "-1-" in cid else ("Papers 2 and 3" if l["number"] <= 6 else "Paper 3")
        for _, u in files_of(l):
            want[u] = f"{pre}, {l['title']}: {kind_from(u, 'mark-scheme solutions')}, {papers} {yrs} | JAK Mathematics"

# 4024
for l in C["4024-o-level-mathematics-past-papers"]["lectures"]:
    for _, u in files_of(l):
        want[u] = f"O Level Maths 4024, {l['title']}: {kind_from(u, 'worked solutions')}, Papers 1 and 2 2020-2026 | JAK Mathematics"

# 0607 Core and Extended
for cid, tier in [("0607-igcse-international-mathematics-core-past-papers", "Core"), ("0607-igcse-international-mathematics-past-papers", "Extended")]:
    for l in C[cid]["lectures"]:
        t = l["title"]
        m = re.match(r"All of (.+) in one booklet$", t)
        if m: t = f"{m.group(1)} (all subtopics)"
        m = re.match(r"Mixed questions with an? (.+) part$", t)
        if m: t = f"{m.group(1)}, mixed questions"
        for lab, u in files_of(l):
            k = (lab or kind_from(u, "worked solutions")).lower()
            want[u] = f"IGCSE 0607 International Maths {tier}, {t}: {k} | JAK Mathematics"

todo = []
for u, t in sorted(want.items()):
    if FILT and not any(u.startswith("materials/" + f) for f in FILT): continue
    p = os.path.join(R, u)
    if not os.path.exists(p): print("MISSING", u); continue
    cur = str(PdfReader(p).metadata.get("/Title", ""))
    if cur != t: todo.append((p, cur, t))
print(len(want), "mapped;", len(todo), "to change")
for p, cur, t in todo[:8]: print(" ", os.path.basename(p), "|", cur, "->", t)
if APPLY:
    for i, (p, cur, t) in enumerate(todo):
        n0 = len(PdfReader(p).pages)
        w = PdfWriter(p, incremental=True)
        w.add_metadata({"/Title": t})
        tmp = p + ".tmp"
        with open(tmp, "wb") as fh: w.write(fh)
        r = PdfReader(tmp)
        assert len(r.pages) == n0 and str(r.metadata["/Title"]) == t, p
        os.replace(tmp, p)
    print("applied", len(todo))
