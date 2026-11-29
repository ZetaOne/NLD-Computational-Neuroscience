#!/usr/bin/env python3
"""build.py -- the website "Books on NLD-Computational-Neuroscience".

    .venv/bin/python art/make_art.py     (only when a motif or stage changes)
    .venv/bin/python build.py
    cd site && git add -A && git commit -m "..." && git push

site/ is the git repo (GitHub Pages, main /). The builder rewrites everything except .git and art/.
"""
import html
import json
import re
import shutil
from pathlib import Path

from books import BOOKS, ME

HERE = Path(__file__).resolve().parent
OUT, WEB, ART = HERE / "site", HERE / "web", HERE / "art" / "out"
TITLE = "Books on NLD-Computational-Neuroscience"
SITE = "https://zetaone.github.io/NLD-Computational-Neuroscience/"
REPO = "https://github.com/ZetaOne/NLD-Computational-Neuroscience"
PYX, XWEB = "https://zetaone.github.io/pyauto-xpp/", "https://zetaone.github.io/XPPAUT-Web/"
XPP = "https://sites.pitt.edu/~phase/bard/bardware/xpp/xpp.html"
FONTS = ("https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=JetBrains+Mono:wght@500"
         "&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap")
e = html.escape

# the series mark: a closed orbit with its phase point
MARK = ('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="mk" viewBox="0 0 40 40">'
        '<rect x="1.5" y="1.5" width="37" height="37" rx="9" fill="none" stroke="currentColor" stroke-width="2"/>'
        '<path d="M9.5 24.5C8.6 15.5 22 7.8 29.4 13.6c5.6 4.4 1.2 13.6-8.2 15.4-6 1.1-11.2-.6-11.7-4.5Z" fill="none" '
        'stroke="currentColor" stroke-width="2"/><circle cx="29.4" cy="13.6" r="3" fill="currentColor"/></symbol></svg>')
FAVICON = ("data:image/svg+xml," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Crect width='40' height='40' "
           "rx='9' fill='%23131210'/%3E%3Cpath d='M9.5 24.5C8.6 15.5 22 7.8 29.4 13.6c5.6 4.4 1.2 13.6-8.2 15.4-6 1.1-11.2-.6-11.7-4.5Z' "
           "fill='none' stroke='%23e2b46a' stroke-width='2.4'/%3E%3Ccircle cx='29.4' cy='13.6' r='3.2' fill='%23e2b46a'/%3E%3C/svg%3E")


def motif_svg(b):
    """art/out/<slug>.json -> site/art/<slug>-motif.svg in the book's foil colour (1000 x 800)."""
    m = json.loads((ART / f"{b['slug']}.json").read_text())
    ink = b["colors"]["ink"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 800"><g transform="scale(1 .8)" fill="none" '
             f'stroke="{ink}" stroke-linecap="round" stroke-linejoin="round">']
    thin = 2.6 if b["slug"] != "statmech" else 3.4
    for d in m.get("nullclines", []):
        parts.append(f'<path d="{d}" stroke-width="2.4" stroke-dasharray="12 9" opacity=".8"/>')
    for d in m["lines"]:
        parts.append(f'<path d="{d}" stroke-width="{thin}" opacity=".85"/>')
    if m.get("cycle"):
        parts.append(f'<path d="{m["cycle"]}" stroke-width="9"/>')
    parts.append("</g></svg>")
    (OUT / "art" / f"{b['slug']}-motif.svg").write_text("".join(parts))


def wash(b):
    """site/art/<slug>-wash.jpg: the stage backdrop faded into the book's paper colour (the light book page)."""
    from PIL import Image, ImageEnhance, ImageFilter
    im = Image.open(OUT / "art" / f"{b['slug']}-stage.jpg").convert("RGB").resize((1600, 1000), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.2).filter(ImageFilter.GaussianBlur(1.2))
    paper = Image.new("RGB", im.size, b["colors"]["paper"])
    Image.blend(paper, im, .2).save(OUT / "art" / f"{b['slug']}-wash.jpg", quality=80, optimize=True, progressive=True)


def light_style(b, root):
    c = b["colors"]
    return (f'--cloth:{c["cloth"]};--foil:{c["ink"]};--ink:{c["text"]};--acc:{c["accent"]};--paper:{c["paper"]};'
            f'--tint:{c["paper"]};--wash:url({root}art/{b["slug"]}-wash.jpg)')


def style(b, root=None):
    c = b["colors"]
    m = f';--motif:url({root}art/{b["slug"]}-motif.svg)' if root else ""
    return f'--cloth:{c["cloth"]};--ink:{c["ink"]};--tint:{c["tint"]}{m}'


def cover(b, root):
    long = " long" if len(b["cover_title"]) == 1 and len(b["cover_title"][0]) > 18 else ""
    t = "".join(f"<span>{e(s).replace('-', '-<wbr>')}</span>" for s in b["cover_title"])
    pre = '<span class="pre">IN PREPARATION</span>' if b["status"] != "online" else ""
    return (f'<div class="cv" style="{style(b)}"><div class="t{long}">{t}</div>{pre}'
            f'<img class="mo" src="{root}art/{b["slug"]}-motif.svg" alt="" draggable="false">'
            f'<svg class="mk" aria-hidden="true"><use href="#mk"/></svg></div>')


def spine(b):
    fs = ' style="font-size:34cqw"' if len(b["spine"]) > 18 else ""
    return (f'<div class="spn" style="{style(b)}"><div class="st"{fs}>{e(b["spine"])}</div>'
            f'<svg class="mk" aria-hidden="true"><use href="#mk"/></svg></div>')


def back(b):
    first = b["blurb"][0]
    if len(first) > 420:
        first = first[:first.rfind(" ", 0, 400)] + " …"
    return f'<div class="bkc" style="{style(b)}"><p>{first}</p><svg class="mk" aria-hidden="true"><use href="#mk"/></svg></div>'


def book3d(b, root):
    return (f'<div class="b3" style="{style(b)}"><div class="f">{cover(b, root)}</div><div class="bk">{back(b)}</div>'
            f'<div class="sp">{spine(b)}</div><div class="pg"></div><div class="tp"></div><div class="bt"></div></div>')


def href(b, root):
    return f"{root}book/{b['slug']}/"


def soon(root):
    return f"{root}soon/"


def data_json(root):
    return json.dumps([{"title": b["title"], "read": b["read"], "href": href(b, root), "soon": soon(root), "colors": b["colors"]}
                       for b in BOOKS])


def ticker(root, cur):
    tk = []
    for i, b in enumerate(BOOKS):
        tag = "Online" if b["status"] == "online" else "In preparation"
        short = b["cover_title"][0]
        on = " on" if i == cur else ""
        tk.append(f'<a class="tk{on}" data-i="{i}" href="{href(b, root)}">{e(short)}<sup>({tag})</sup></a>')
    return f'<div class="ticker" aria-label="Books"><div class="track">{"".join(tk)}</div></div>'


def head(title, desc, root, extra="", img="wilson-cowan"):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}art/{img}-cover.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b0b0a">
<link rel="icon" href="{FAVICON}">
<link rel="apple-touch-icon" href="{root}icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{root}style.css">
{extra}</head>"""


def topbar(root, sub_left, sub_right):
    return f"""<header class="top">
  <div class="topbar">
    <a class="word" href="{root}"><span class="wl">NLD-COMPUTATIONAL-NEUROSCIENCE</span><span class="ws">NLD &middot; BOOKS</span> <b>&middot; BOOKS</b></a>
    <nav class="topnav mono" aria-label="Site">
      <a href="{root}#catalogue">[ B ]ooks</a><a class="opt" href="{root}#about">[ A ]bout</a>
      <a href="{PYX}" target="_blank" rel="noopener">pyauto-xpp &#8599;</a>
    </nav>
  </div>
  <div class="sub mono">{sub_left}{sub_right}</div>
</header>"""


def footer(root):
    return f"""<footer>
  <div>Made by <a href="https://github.com/ZetaOne" target="_blank" rel="noopener">JKG</a> + Claude.
    Every simulation is computed with <a href="{XPP}" target="_blank" rel="noopener">XPPAUT</a> by G. Bard Ermentrout,
    through <a href="{PYX}" target="_blank" rel="noopener">pyauto-xpp</a>.</div>
  <div class="mono"><a href="{XWEB}" target="_blank" rel="noopener">XPPAUT-Web</a> &nbsp;&middot;&nbsp;
    <a href="{REPO}" target="_blank" rel="noopener">Source of this site</a></div>
</footer>"""


def note(root, mode="strip"):
    """The disclaimer (web/disclaimer.js, from release/): a card on the first visit to the home page, a note elsewhere."""
    return f'<script src="{root}disclaimer.js" data-key="books" data-mode="{mode}" data-report="{REPO}/issues" defer></script>'


def scripts(root, mode="strip"):
    return (f'<script type="application/json" id="books-data">{data_json(root)}</script>\n<script src="{root}app.js" defer></script>\n'
            + note(root, mode))


# =============================================================================
def index():
    root = "./"
    slots = "".join(f'<div class="slot" data-i="{i}"{" hidden" if i else ""}>{book3d(b, root)}</div>' for i, b in enumerate(BOOKS))
    bgs = "".join(f'<img src="art/{b["slug"]}-stage.jpg" alt="" draggable="false"{" class=on" if not i else ""}>' for i, b in enumerate(BOOKS))
    b0 = BOOKS[0]
    shelf = []
    for i, b in enumerate(BOOKS):
        open_ = (f'<a class="pill read-pulse" href="{b["read"]}" target="_blank" rel="noopener">+ Open book +</a>' if b["read"]
                 else f'<a class="pill" href="{soon(root)}">+ In preparation +</a>')
        shelf.append(f'<div class="sb" data-i="{i}" tabindex="0" role="group" aria-label="{e(b["title"])}">{spine(b)}'
                     f'<div class="fr">{cover(b, root)}</div><div class="acts"><a class="pill" href="{href(b, root)}">+ Book details +</a>'
                     f'{open_}</div></div>')
    ghosts = "".join('<div class="sb ghost" aria-hidden="true"><div class="spn"></div></div>' for _ in range(3))
    desc = "Guided readings of research papers in nonlinear dynamics and computational neuroscience, every figure computed with XPPAUT."
    body = f"""{head(TITLE, desc, root)}
<body class="themed" data-page="home" data-cur="0" data-root="{root}" style="{style(BOOKS[0])}">
{MARK}
{topbar(root, '<span class="lbl">[ New &amp; forthcoming ]</span>', '<span class="lbl keys">[&larr; &rarr;] turn the shelf &middot; drag a book to turn it</span>')}
<main>
<div class="stage-wrap" style="padding-top:0">{ticker(root, 0)}</div>
<div class="stage-wrap">
  <div class="stage" aria-label="Featured books">
    <div class="bgs">{bgs}</div><div class="shade"></div>
    <div class="shadow"></div>
    {slots}
  </div>
  <div class="cap mono">
    <span class="capname"><span aria-hidden="true">[&#9656;]</span> <span class="nm">{e(b0["title"])}</span> <span class="count">1 of {len(BOOKS)}</span></span>
    <span class="acts"><a href="#" data-step="-1" aria-label="Previous book">[&larr;]</a><a href="#" data-step="1" aria-label="Next book">[&rarr;]</a>
      <a class="open read-pulse" href="{b0["read"]}" target="_blank" rel="noopener">Open book [+]</a><a class="det" href="{href(b0, root)}">View details [+]</a></span>
  </div>
</div>

<section class="cat" id="catalogue" aria-labelledby="h-cat">
  <div class="head mono"><span class="lbl" id="h-cat">[ Full catalogue ]</span><span class="lbl">[ {len(BOOKS)} books ]</span></div>
  <div class="shelf">{"".join(shelf)}{ghosts}</div>
  <div class="shelf-cap mono"><span class="lbl"><span class="hov">Point at a spine to take the book out</span><span class="tch">Tap a spine to take the book out; tap again to open it</span></span><span class="lbl">More to come</span></div>
</section>

<section class="about" id="about" aria-labelledby="h-about">
  <div><span class="lbl mono">[ About the series ]</span><h2 id="h-about">Read it, run it:</h2></div>
  <div>
    <p>Each book is a guided reading of research papers in nonlinear dynamics and computational neuroscience,
       built up from the first ideas to the papers' own results. Every figure is computed, not drawn: the simulations
       and bifurcation diagrams come from G. Bard Ermentrout's <a href="{XPP}" target="_blank" rel="noopener">XPPAUT</a>, run from
       Python through <a href="{PYX}" target="_blank" rel="noopener">pyauto-xpp</a>, and the code behind each one is a click away.</p>
    <p>The books are free to read in the browser or as a PDF, with a slide deck for each chapter, the code of every figure
       and a study kit of XPP files and notebooks. Highlights, notes and where you stopped are kept in your own browser only.</p>
    <div class="links"><a class="pill" href="{PYX}" target="_blank" rel="noopener">+ pyauto-xpp +</a>
      <a class="pill" href="{XWEB}" target="_blank" rel="noopener">+ XPPAUT-Web +</a>
      <a class="pill" href="{XPP}" target="_blank" rel="noopener">+ XPPAUT +</a></div>
  </div>
</section>
</main>
{footer(root)}
{scripts(root, "banner")}
</body>
</html>
"""
    (OUT / "index.html").write_text(body)


def inside(b):
    """Part by part: every chapter with its subtitle, opening lines, sections, thumbnail, read and slides links."""
    f = ART / f"{b['slug']}-contents.json"
    if not f.exists():
        return ""
    c = json.loads(f.read_text())
    online = b["status"] == "online"
    out = []
    for p in c["parts"]:
        rows = []
        for ch in p["chapters"]:
            num = re.sub(r"\D", "", ch["kicker"]) or ch["id"][-2:]
            title = e(ch["title"])
            if online:
                title = f'<a href="{b["read"]}#{ch["id"]}" target="_blank" rel="noopener">{title}</a>'
                acts = (f'<a class="pill ink" href="{b["read"]}#{ch["id"]}" target="_blank" rel="noopener">+ Read +</a>'
                        + (f'<a class="pill ink" href="{b["site"]}{ch["deck"]}" target="_blank" rel="noopener">+ Slides +</a>' if ch["deck"] else ""))
            else:
                acts = '<span class="pill ink off">In preparation</span>'
            secs = "".join(f"<li>{e(x)}</li>" for x in ch["sections"])
            rows.append(f"""<article class="chap"><div class="no">{num}</div>
  <div class="tx"><h3>{title}</h3><p class="cs">{e(ch["sub"])}</p><p class="ld">{e(ch["lede"])}</p>
    {f'<ol class="secs">{secs}</ol>' if secs else ''}<div class="ca">{acts}</div></div></article>""")
        out.append(f"""<div class="part"><div class="ph"><span class="mono lbl">[ {e(p["kicker"])} ]</span><h2>{e(p["title"])}</h2>
  <p>{e(p["blurb"])}</p></div>{"".join(rows)}</div>""")
    apps = "".join(f'<li><b>{chr(65 + k)}</b>' + (f'<a href="{b["read"]}#{a["id"]}" target="_blank" rel="noopener">{e(a["title"])}</a>' if online else e(a["title"]))
                   + (f' <i>{e(a["sub"])}</i>' if a["sub"] else "") + "</li>" for k, a in enumerate(c["appendices"]))
    return f"""<section class="inside" id="inside" aria-labelledby="h-inside">
  <div class="ih"><span class="mono lbl">[ Inside the book ]</span><h2 id="h-inside">Inside:</h2></div>
  {"".join(out)}
  <div class="part"><div class="ph"><span class="mono lbl">[ Tools and reference ]</span><h2>Appendices</h2></div><ol class="apps">{apps}</ol></div>
</section>"""


def book_page(i, b):
    root = "../../"
    st = b["stats"]
    if b["status"] == "online":
        rows = (f'<a class="read-pulse" href="{b["read"]}" target="_blank" rel="noopener">Read online<span class="k">in the browser &#8599;</span></a>'
                f'<a href="{b["pdf"]}" target="_blank" rel="noopener">PDF<span class="k">{st["pages"]} pages &#8599;</span></a>'
                f'<a href="{b["site"]}" target="_blank" rel="noopener">Slide decks, code and study kit<span class="k">{st["decks"]} decks &#8599;</span></a>'
                f'<a href="{b["repo"]}" target="_blank" rel="noopener">Source<span class="k">GitHub &#8599;</span></a>')
    else:
        rows = "".join(f'<a href="{soon(root)}">{t}<span class="k">in preparation</span></a>'
                       for t in ("Read online", "PDF", "Slide decks, code and study kit", "Source"))
    n = b["first_chapter"]
    toc = []
    for pt, chs in b["parts"]:
        lis = []
        for c in chs:
            lis.append(f"<li><b>{n}</b>{e(c)}</li>"); n += 1
        toc.append(f"<h3>{e(pt)}</h3><ol>{''.join(lis)}</ol>")
    toc.append("<h3>Tools and Reference</h3><ol>" + "".join(f"<li><b>{chr(65 + k)}</b>{e(a)}</li>" for k, a in enumerate(b["appendices"])) + "</ol>")
    stats = f'{st["chapters"]} chapters &middot; {st["appendices"]} appendices' + (f' &middot; {st["pages"]} pages' if st["pages"] else "")
    desc = " ".join(p for p in b["blurb"])
    body = f"""{head(f'{b["title"]} — {TITLE}', b["subtitle"], root, img=b["slug"])}
<body class="book-page themed light" data-page="book" data-cur="{i}" data-root="{root}" style="{light_style(b, root)}">
{MARK}
{topbar(root, '<span class="lbl">[ ' + ('Online' if b["status"] == "online" else 'In preparation') + ' ]</span>', f'<a class="lbl home" href="{root}">&larr; <span class="wl">[Esc] to home</span><span class="ws">Home</span></a>')}
<main>
<div class="stage-wrap">{ticker(root, i)}</div>
<div class="bp">
  <div>
    <div class="stage" aria-label="{e(b["title"])}, drag to turn">
      <div class="bgs"><img class="on" src="{root}art/{b["slug"]}-stage.jpg" alt="" draggable="false"></div><div class="shade"></div>
      <div class="shadow"></div>
      <div class="slot in">{book3d(b, root)}</div>
    </div>
    <div class="cap mono"><span><span aria-hidden="true">[&#9656;]</span> {e(b["title"])}</span><span class="lbl">drag to turn</span></div>
  </div>
  <article class="info">
    <div class="row1 mono lbl">[ Manuscript ]</div>
    <h1>{e(b["title"])}</h1>
    <p class="after">+ {e(b["after"])} +</p>
    <div class="blk desc"><div class="mono lbl">[ Description ]</div>
      <p class="subt" style="text-indent:0">{e(b["subtitle"])}</p>
      {"".join(f"<p>{p}</p>" for p in b["blurb"])}</div>
    <div class="blk"><div class="mono lbl">[ Read ]</div><div class="rows">{rows}</div></div>
    <div class="blk"><div class="mono lbl">[ Contents ]</div><div class="mono stats" style="margin-top:8px;opacity:.75">{stats}</div>
      <ol class="parts">{"".join(f"<li>{e(pt)}</li>" for pt, _ in b["parts"])}</ol>
      <p style="margin:14px 0 0"><a class="pill ink" href="#inside">+ Inside the book &darr; +</a></p></div>
  </article>
</div>
{inside(b)}
</main>
{footer(root)}
{scripts(root)}
</body>
</html>
"""
    d = OUT / "book" / b["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(body)


def soon_page():
    root = "../"
    (OUT / "soon").mkdir(exist_ok=True)
    (OUT / "soon" / "index.html").write_text(f"""{head(f'In preparation — {TITLE}', 'This book is being written.', root, '<meta name="robots" content="noindex">')}
<body data-page="soon" data-root="{root}">
{MARK}
{topbar(root, '<span class="lbl">[ In preparation ]</span>', f'<a class="lbl" href="{root}">&larr; Home</a>')}
<main class="blank"><div><h1>In preparation</h1><p>This page is not written yet.</p>
<p class="mono"><a href="{root}">&larr; Back to the books</a></p></div></main>
{footer(root)}
{note(root)}
</body>
</html>
""")


def readme():
    lines = "\n".join(f"- **{b['title']}**: " + (f"[the book]({b['site']})" if b["site"] else "in preparation") for b in BOOKS)
    (OUT / "README.md").write_text(f"""# {TITLE}

**The website: {SITE}**

Guided readings of research papers in nonlinear dynamics and computational neuroscience. Every figure
is computed with Bard Ermentrout's [XPPAUT]({XPP}) through [pyauto-xpp]({PYX}).

{lines}

## About this repository

The files here are generated by a small builder (book list, cover art computed from each book's model,
pages, in [`source/`](source/)); changes go into the builder, not into these files. GitHub Pages publishes the `main` branch.

Made by [JKG](https://github.com/ZetaOne) + Claude.
""")


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "art").mkdir(exist_ok=True)
    for b in BOOKS:
        motif_svg(b)
        wash(b)
    for f in WEB.iterdir():
        shutil.copy2(f, OUT / f.name)
    index()
    for i, b in enumerate(BOOKS):
        book_page(i, b)
    soon_page()
    readme()
    src = OUT / "source"
    if src.exists():
        shutil.rmtree(src)
    (src / "art").mkdir(parents=True)
    for f in ("books.py", "build.py", "cover_png.py", "contents.py"):
        shutil.copy2(HERE / f, src / f)
    shutil.copy2(HERE / "art" / "make_art.py", src / "art" / "make_art.py")
    shutil.copytree(WEB, src / "web")
    (OUT / ".nojekyll").write_text("")
    print(f"built {OUT}: {len(BOOKS)} books")


if __name__ == "__main__":
    main()
