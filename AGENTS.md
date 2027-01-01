# Instructions for AI assistants editing this website

This is the teaching website of Dr. Junaid Alam Khan (Associate Professor of Mathematics, IBA Karachi). It is a static site: `assets/js/app.js` renders everything from two JSON files. **Almost every request is a change to `content/courses.json` or `content/site.json`, plus adding PDFs under `materials/`.** Do not edit `app.js`, `index.html` or `styles.css` unless the owner asks for a design or behaviour change.

## Rules

1. Never invent credentials, dates, awards, publications or course history. The CV (`files/CV_Junaid_Alam_Khan.pdf`) is the authority for biographical facts.
2. Keep JSON valid (double quotes, no trailing commas). Preserve existing key order and 2-space indentation.
3. Paths are relative with no leading slash: `materials/linear-algebra/LA-03-independence.pdf`.
4. Dates are `YYYY-MM-DD`. Set `updated` to today's date whenever you add or replace a lecture's files; this drives *Latest teaching materials* and the “New” badge (14 days).
5. After every change run `node tools/check-content.mjs` and fix anything it reports.
6. Teaching comes first: keep the three course tabs and Teaching (the `#teaching` page, which is the online tutoring page) ahead of Research and Developer in the navigation.

## `content/courses.json`

```jsonc
{
  "courses": [
    {
      "id": "linear-algebra",          // URL id: lowercase, digits, hyphens; unique; page is #course-<id>
      "title": "Linear Algebra",
      "level": "Undergraduate",        // "Undergraduate" | "Graduate" | "Secondary"
      "group": "university",           // Courses page tab: "university" | "aku-eb" (AKU-EB) | "cambridge" (Cambridge Board); if missing, Secondary → cambridge, others → university
      "status": "active",              // "active" = has a course page; "archived" = listed under "Also taught"
      "featured": true,                // show card on the homepage
      "order": 1,                      // sort order (smaller first)
      "icon": "matrix",                // matrix | graph | integral | group | topology | curve | arrow
      "term": "Fall 2026",             // optional
      "summary": "One line for the course card.",
      "description": "Paragraph for the course page.",
      "prerequisites": "", "textbook": "",
      "cvTitle": "",                   // name as on the CV if different, e.g. "Abstract Algebra I"
      "coveredBy": "",                 // for an archived course whose material lives on another page (e.g. "calculus")
      "lectures": [
        {
          "number": 1,                  // unique within the course
          "title": "Systems of Linear Equations and Row Reduction",
          "topic": "Linear Systems",    // lectures are grouped under this heading
          "summary": "Short description.",
          "lecture": "https://drive.google.com/file/d/<FILE_ID>/view",     // main lecture PDF: Drive link or materials/... path
          "slides": "",                                                     // "" if none
          "notes": "",                                                      // "" if none
          "extras": [ { "label": "Problem Set 1", "type": "problems", "url": "materials/linear-algebra/LA-PS01.pdf" } ],
          // extras.type: lecture | problems | solutions | notes | slides | other
          "video": "",                  // optional YouTube link; shows a "Watch" button
          "updated": "2026-09-08"
        }
      ]
    }
  ]
}
```

Google Drive links (`https://drive.google.com/file/d/<ID>/view`) open in Drive's viewer; the file must be shared as "Anyone with the link". Linear Algebra lectures live in the Drive folder `LinearAlgebra_Lectures_VisualEnhanced`.

A lecture with no `lecture`, `slides`, `notes` or `extras` shows as “Coming soon”.

## Common tasks

**Add a lecture with slides.** Copy the PDF to `materials/<course-id>/` using the pattern `<CODE>-<NN>-<short-title>.pdf` (codes: LA, GT, CAL, AA; invent a short code for new courses). Append a lecture object with the next number, or fill in the existing “Coming soon” lecture with that number. Set `updated`.

**Replace slides.** Overwrite the file (or add a new file and point `slides` at it) and set `updated` to today.

**Activate a course from the CV list.** Find it in `courses.json` (all CV courses are already present as `archived`), set `status` to `"active"`, write `summary` and `description`, choose an `icon`, optionally `featured: true`, and add lectures.

**Add a brand-new course.** Append a course object with a new unique `id`, a suitable `order` and its `group`.

**Course groups in the main menu.** There is no single Courses tab. The main menu has three tabs in its place, Undergraduate Courses (`#courses-university`), Cambridge O & A Level (`#courses-cambridge`) and AKU-EB Matric & Inter (`#courses-aku-eb`), each its own page with no sub-tabs. Each course's `group` decides its tab: `linear-algebra` and `graph-theory` are `university`; `matric-mathematics` and its subfolders `aku-eb-class-10-linear-inequalities` (Class 10 Unit 7 lecture in 8 PDF parts), `aku-eb-class-10-regular-polygons` (Class 10 Unit 13 lecture in 5 PDF parts) and `aku-eb-class-10-vectors` (Class 10 Unit 8 lecture in 5 PDF parts; all `itemLabel` "Part", files in `materials/<id>/`, see each README) are `aku-eb`; the 9709, 4024, 0580 and 0607 folders and their subfolder courses are `cambridge`. A course page or topic page highlights its group's tab, and its breadcrumb starts with that tab's name. Old links keep working: `#courses` opens the tab the visitor last used, or Undergraduate Courses, and `#courses-school` opens Cambridge O & A Level. "Also taught" (archived IBA courses) shows under Undergraduate Courses. To move a course, change its `group`. The tab names and intros are the `GROUPS` list in `app.js`.

**Update the homepage notice.** `site.json → announcement` (`show`, `text`, `link`).

**Add a YouTube video to a lecture.** Set that lecture's `video` to the video URL. For several language versions use `videos: [{"label": "English", "url": ...}, {"label": "Urdu/Hindi", "url": ...}]`.

**Units with a booklet or playlist.** A course may have `units: [{name, summary, booklet, playlists: [{label, url}]}]`. `name` must equal the `topic` of that unit's lectures; the booklet (PDF path or Drive link) and playlists are shown above those lectures. The course `matric-mathematics` (9th & 10th Mathematics, AKU-EB and other boards) uses this: one booklet per unit from the Drive folder `AKU-EB-9th & 10th-Mathematics`, and lectures that are video-only. `unitNumber` is the lecture number shown within its unit (the `number` stays unique across the course). A unit may also have `cover` and `coverAlt`, like a course cover (1200 px JPEG with `-640.webp` and `-1200.webp` beside it); it replaces the icon on the unit card and on the unit page. The 12 `matric-mathematics` units use one each, from `materials/matric-mathematics/units/`. A lecture or chapter row may also have `cover` and `coverAlt` (same image set); it shows as a thumbnail at the start of the row on the course page. The chapter rows of the three 9709 courses use one each, `materials/<course>/chapter-NN-<title>/chapter-NN-<title>-cover-1200.jpg`; each chapter has its own light colour, the same in the Pure 1 solutions and past papers. The static 9709 topic pages (`9709-pure-mathematics-*-<title>.html`) show the solutions banner under the title and use it as `og:image`; the Pure 1 pages also show the past-papers banner in the past-paper section. If those pages are regenerated, keep the banners.

**Link a course to its book.** Set the course `book` to the `id` of a book in `site.json → books`. The course page then shows "Course book", "Read the book" and "Download PDF" buttons under the course facts; "Course book" goes to the Books page (`#books`). `linear-algebra` and `graph-theory` use their own book ids.

**Chapter rows instead of lectures.** Set the course `itemLabel` (e.g. `"Chapter"`) and its rows read "Chapter 01", "3 of 9 chapters posted" instead of "Lecture". The course `9709-pure-mathematics-1-solutions` (solutions to the Cambridge Pure Mathematics 1 coursebook) uses this: one row per chapter, files in `materials/9709-pure-mathematics-1-solutions/chapter-NN-<title>/`. Its rows are in book order (Chapters 1–3, Cross-topic review 1, Chapters 4–6, Review 2, Chapters 7–9, Review 3, Practice exam-style paper): `number` is the position, `unitNumber` the chapter or review number shown, a row's `tag` (e.g. "Review", "Practice") and `numLabel` (e.g. "Paper") override the label, and the course `countLabel` ("sections") is the word used in counts. Folders for the extra rows are `cross-topic-review-1..3` and `practice-exam-paper`. To post a chapter's solutions, put the PDF in that chapter's folder, add `{"label": "Solutions", "type": "solutions", "url": "materials/9709-pure-mathematics-1-solutions/chapter-01-quadratics/P1-01-quadratics-solutions.pdf"}` to the chapter's `extras` and set `updated`. Never upload the coursebook itself. The topic-wise past papers are a separate course, `9709-pure-mathematics-1-past-papers` (rows 1–9, one per chapter, `number` and `unitNumber` = chapter, topic "Topic-wise past papers"): Cambridge past-paper questions by chapter with mark-scheme solutions, files in `materials/9709-pure-mathematics-1-past-papers/chapter-NN-<title>/`, posted as three extras, `Past-paper questions` (type problems), `Answer key` (type solutions) and `Mark-scheme solutions` (type solutions), files `P1-NN-<title>-past-papers.pdf`, `-past-paper-answers.pdf`, `-past-paper-solutions.pdf`.

**Hide facts on a course page.** `hideFacts` lists facts not to show under the course title: any of `Level`, `Offering`, `Prerequisites`, `Textbook`, `Materials`. `linear-algebra` hides `Offering` and `Materials` (the term still shows on its course card).

**Tutorials (homework with video solutions).** A course may have `tutorials: {heading, summary, playlist, items: [{number, title, covers, summary, homework, homeworkLabel, video, duration, updated}]}`. It is shown as a "Tutorials" section below the lectures on the course page (anchor `#tutorials`), one row per item with View/Download homework and Watch tutorial buttons, and a playlist button in the heading. `homework` is a PDF path or a Drive link shared "Anyone with the link". The course `linear-algebra` uses this for Tutorials 6–11: homework PDFs in the Drive folder `LinearAlgebra_Weekly_Homeworks`, videos from the "Linear Algebra Tutorials" playlist on the JAK Mathematics channel. To add a tutorial, append an item with the next `number` and set `updated` to today. An item can instead list several videos in `videos: [{label, url, duration}]` (one button each, e.g. a review in parts), and can replace the row label with `tag` (shown instead of "Tutorial") and `numLabel` (shown instead of the number) and the view button text with `viewLabel`. Item 100 is the Final Exam Review: the model final paper (Drive file in the same folder) with its three YouTube parts.

**Add a SINGULAR library or repository (Developer page).** Append to `site.json → research.software`: `{name, title, platform, authors, text, availability, url, repo}`. Use `repo` for a GitHub URL; leave it empty for libraries shipped with SINGULAR. Other repositories on the GitHub profile are listed automatically on the live site.

**Add a research interest.** Append `{title, text}` to `site.json → research.interests`.

**Change profile links.** `site.json → links` (`github`, `youtube`, `youtubeUrdu`, `linkedin`, `scholar`, `researchgate`). Empty values are hidden. `scholar` and `researchgate` also appear as buttons on the Research page.

**Update office hours / contact.** `site.json → officeHours`, `office`, `email`.

**Add an award, thesis or publication.** Append to `site.json → awards` (set `teaching: true` only for teaching awards), `supervision.phd|masters|undergraduate`, or `research.publications`. Only with a source the owner has provided.

## `content/site.json` keys

`name, shortName, title, department, institution, institutionShort, email, whatsappNumber (WhatsApp chat number as shown, e.g. "+92 328 2955599"; shown on Contact, in the footer and in the Teaching page closing band as a wa.me click-to-chat link, and on the static /online-maths-tutoring page), links{github,youtube,youtubeUrdu,linkedin,scholar,researchgate,iba}, cvPdf, photo, heroIntro, announcement{show,text,link}, teachingSummary, teachingApproach[{title,text}], officeHours, office, studentNote, bio[paragraphs], education[{degree,institution,period,details[]}], appointments[{role,institution,period}], leadership[{role,institution,period,details[]}], service[{role,period}], awards[{title,body,year,teaching}], supervision{phd[],masters[],undergraduate[] of {student,title,year}}, research{summary,interests[{title,text}],software[{name,title,platform,authors,text,availability,url,repo}],publications[{title,authors,venue,year,doi,url}]}, devLinks[{title,text,url}], technologies[{name,text}], tutoring{tagline,heading,headline,headlineEm,intro,emailSubject,pills[],levels[{title,codes,text,link}],approachHeading,approach[{title,text}],steps[{title,text}],ctaHeading,ctaText,whatsappHeading,whatsappText,whatsappButton,whatsappEnquiryButton,whatsappEnquiryNote,whatsappEnquiryText,heroButtonNotes{email,material,whatsapp}} (the online tutoring page, #teaching, menu tab "Teaching": a coloured hero with `headline` + highlighted `headlineEm` as the big title, `tagline` above it, `pills` as syllabus chips and the first teaching award as a badge; `heading` and `intro` also feed the static /online-maths-tutoring page; `ctaHeading`/`ctaText` fill the closing call-to-action band; `whatsapp*` caption a WhatsApp channel box (link `links.whatsapp`) under the free material. `whatsappEnquiry*` set the green floating "WhatsApp me about tuition" button at the bottom right of the Teaching page (`whatsappEnquiryButton` its label, `whatsappEnquiryNote` the small line above it, `whatsappEnquiryText` the message that WhatsApp prefills; the hero and closing-band WhatsApp buttons use the same prefilled message). Never add fees, results, testimonials or student numbers the owner hasn't given)`

**After changing `app.js` or `styles.css`,** raise the `?v=` date in their two links in `index.html` (e.g. `?v=20261224`) so browsers load the new files instead of a cached copy.

## Checking your work

```bash
node tools/check-content.mjs         # must print "Content OK"
python3 -m http.server 8000          # then open http://localhost:8000/#course-<id>
```

**Course cover image.** A course may set `cover` (path to a 1200 px wide JPEG, e.g. `materials/<course-id>/cover-1200.jpg`) and `coverAlt` (a short description). Put WebP copies named `cover-640.webp` and `cover-1200.webp` in the same folder; the page picks the right size. The cover replaces the icon at the top of the course card and beside the title on the course page (above the title on phones). Keep the images 16:9 (1200×676). The 9709 courses, `matric-mathematics`, `linear-algebra` and `graph-theory` use one (full-size originals and the scripts that drew them are kept outside the repo).

**Textbook box.** `textbookInfo: {title, authors, publisher, isbn, url, urlLabel}` shows a text-only "Textbook" box under the facts on the course page (no cover image, never the book file). `9709-pure-mathematics-1-solutions` (ISBN 9781108407144) and `9709-pure-mathematics-2-3-solutions` (ISBN 9781108407199) use it, linking to Cambridge's page via https://www.cambridge.org/<ISBN>, and hide the plain Textbook fact.

**Related courses.** `related: ["<course-id>", …]` puts a "See also: <title>" button for each under the facts on the course page. The two 9709 Pure Mathematics 1 courses link to each other this way: `9709-pure-mathematics-1-solutions` (coursebook solutions) and `9709-pure-mathematics-1-past-papers` (topic-wise past papers, files in `materials/9709-pure-mathematics-1-past-papers/`, cover in the same folder).

**Pure Mathematics 2 & 3 solutions.** Course `9709-pure-mathematics-2-3-solutions` follows the same pattern as the P1 coursebook solutions: rows in book order (Chapters 1–3, Cross-topic review 1, Chapters 4–6, Review 2, Chapters 7–9, Review 3, Chapters 10–11, Review 4), files in `materials/9709-pure-mathematics-2-3-solutions/` (see its README). It and `9709-pure-mathematics-1-solutions` link to each other with `related`.

**Folders (courses inside a course).** A course with `children: ["<course-id>", …]` is a folder: its page (`#course-<id>`) shows its banner, description and a card for each child, and the Courses tab and the homepage show the folder card in place of its children. Each child sets `"parent": "<folder-id>"` and keeps its own page and URL; its breadcrumb reads "Cambridge Board courses / <folder> / <child>", where the last part is `folderLabel` if set, otherwise the child's title without the "<folder title>:" prefix. A folder needs `lectures: []`. A course that has its own `units` or `lectures` can also list `children`: it keeps its normal course page and shows the children as cards in a section below the units (heading `childrenHeading`, default "More in this folder", optional `childrenIntro`); its card still counts its own lectures. `matric-mathematics` does this for its Class 10 lecture PDFs (`childrenHeading` "Lecture PDFs"). `node tools/check-content.mjs` checks that `children` and `parent` match. Folders now: `9709-pure-mathematics-1` (children `9709-pure-mathematics-1-solutions`, `9709-pure-mathematics-1-past-papers`; green banner in `materials/9709-pure-mathematics-1/`) and `9709-pure-mathematics-2-3` (children `9709-pure-mathematics-2-3-solutions`, `9709-pure-mathematics-2-3-past-papers`; graphite banner in `materials/9709-pure-mathematics-2-3/`). The four 9709 subfolder courses (Pure 1 and Pure 2 & 3, solutions and past papers) and `4024-o-level-mathematics-past-papers` use a different banner layout from their folders (a diagonal colour panel with the big word SOLUTIONS or PAST PAPERS, like the 0580 Core/Extended banners), files `cover-v2-*` in each course folder; keep them distinct from the folder banners.

**Static Cambridge past-paper pages.** `4024-o-level-mathematics.html`, `0580-igcse-mathematics.html` and `0607-igcse-international-mathematics.html` are plain pages for search engines, built from `content/courses.json` by `python3 tools/make-cambridge-pages.py .`. Rerun it after posting new 4024, 0580 or 0607 topics so these pages list them.

**Search engines (SEO).** Google can't see the `#` routes of the app, so the plain pages in the site root are what it indexes. `python3 tools/seo-build.py .` (re)builds `/linear-algebra`, `/graph-theory` (from `courses.json`) and `/online-maths-tutoring` (the Teaching page, from `site.json → tutoring`), adds the site icon (`favicon.ico`, `assets/img/jak-icon-*.png`), `og:site_name` and the "More from JAK Mathematics" footer to every static page, and rewrites `sitemap.xml` with `<lastmod>` dates. Run it after changing those courses or the tutoring text, after `tools/make-cambridge-pages.py`, and whenever a new static page is added (add it to `KEY_PAGES` in the script if it belongs in the footer). Title pattern for 9709 topic pages: `9709 <Topic>: Pure Maths 1 Solutions and Past Papers` (Pure 2 & 3 the same with "Pure Maths 2 & 3"); keep it if those pages are regenerated. The Pure 2 & 3 topic pages have a "Past-paper practice" section; keep it too.

**PDF titles.** Google lists PDFs as results of their own and shows their built-in Title. `python3 -I tools/set-pdf-titles.py . --apply 9709 4024 0607` sets titles like "9709 Pure Maths 1, Exercise 1A: … (worked solutions) | JAK Mathematics" from `courses.json` (an incremental update: pages and content are untouched). Run it after posting new or replaced 9709, 4024 or 0607 PDFs.

**Topic pages for 4024, 0580 and 0607.** `python3 tools/make-cambridge-topic-pages.py .` builds one Google-visible page per topic, e.g. `/0580-igcse-mathematics-algebra-and-graphs` (Core and Extended booklets on one page), from `courses.json`. After posting new 4024, 0580 or 0607 PDFs run, in order: `tools/make-cambridge-topic-pages.py`, `tools/make-cambridge-pages.py` (adds the topic-page links), `tools/seo-build.py` (icon, footer, sitemap).

**Linear Algebra web edition.** `linear-algebra-book/` is the book as a PreTeXt web book (one page per session, MathJax, the figures as SVG), built outside this repo from the book's LaTeX with the PreTeXt CLI; only the built HTML is kept here. Do not edit its files by hand: rebuild and replace the whole folder. `site.json → books[].web` points to it and shows a "Read the web edition" button on the Books page and on the course page; `tools/seo-build.py` adds its section pages to the sitemap. Every page of the folder carries a `<link rel="canonical">` to its extensionless address (`index.html` points to `frontmatter`), added by the build's last step, so Google does not treat the `.html` and `www` copies as duplicates; a rebuild must keep those tags.

**Books for search engines.** `tools/seo-build.py` also builds `/books` (`books.html`: every book in `site.json → books` with cover, description, PDF and web-edition links, the units and sessions of each web edition, and schema.org `Book` data) and runs `tools/book-seo.py`, which gives every web-edition page its own `<title>` ("<session> – <Book>, Session N"), meta description (the first learning objective without formulas), og/twitter tags, the site icons and JSON-LD (`Book` on `frontmatter`, `Chapter` on unit and session pages), between `<!--book-seo-->` markers. After replacing a web book folder or adding a book, rerun `python3 tools/seo-build.py .` so those tags come back.

**Group Theory web edition.** `group-theory-book/` is the Group Theory book as a PreTeXt web book, built the same way as the Linear Algebra one (outside this repo, from the book's LaTeX; cut-out pages included as figures). `site.json → books[].web` points to it. Do not edit its files by hand: rebuild and replace the whole folder. Its pages carry canonical tags to https://jakmathematics.com/group-theory-book/.

**Graph Theory web edition.** `graph-theory-book/` is the Graph Theory book as a PreTeXt web book (one page per lecture). It was built outside this repo from the 28 lecture .tex files, with the book's editorial parts (unit introductions, objectives, "Where this lecture fits", unit resources) taken from the book PDF. `site.json → books[].web` points to it. Do not edit its files by hand: rebuild and replace the whole folder. Its pages carry canonical tags to https://jakmathematics.com/graph-theory-book/.

**Moved or renamed files.** When a PDF or page that was already live moves or is renamed, add a line `/old/path /new/path 301` to `_redirects` in the site root, so old links and Google results still open. Never delete `_redirects` lines for addresses Google may still know.
