"""contents.py -- pull each book's parts and chapters (title, subtitle, opening lines, sections, deck) out of
its HTML into art/out/<slug>-contents.json, which build.py uses for the book pages.

    .venv/bin/python contents.py                       online books: read from their sites
    .venv/bin/python contents.py statmech=PATH.html    a book that is not online yet: from a local copy
"""
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

from books import BOOKS

OUT = Path(__file__).resolve().parent / "art" / "out"


def text(s):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s))).strip()


def lede(par, n=330):
    t = text(par)
    if len(t) <= n:
        return t
    cut = t.rfind(". ", 0, n)
    return t[:cut + 1] if cut > 120 else t[:t.rfind(" ", 0, n)] + " …"


def parse(src):
    blocks = list(re.finditer(r'<section class="(chapter|part|appendix)[^"]*" id="([^"]+)">', src))
    parts, apps, cur = [], [], None
    for k, m in enumerate(blocks):
        kind, sid = m.group(1), m.group(2)
        end = blocks[k + 1].start() if k + 1 < len(blocks) else len(src)
        body = src[m.end():end]
        if kind == "part":
            title = re.search(r'class="part-title">(.*?)</h1>', body, re.S)
            blurb = re.search(r'class="part-blurb">(.*?)</p>', body, re.S)
            kick = re.search(r'class="part-kicker">(.*?)</div>', body, re.S)
            cur = {"id": sid, "kicker": text(kick.group(1)) if kick else "", "title": text(title.group(1)) if title else "",
                   "blurb": text(blurb.group(1)) if blurb else "", "chapters": []}
            if sid == "appx" or (title and "Reference" in title.group(1)):
                cur = None                       # the appendices come after it
            else:
                parts.append(cur)
            continue
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        if not h1:
            continue
        deck = re.search(r'class="decklink-h" href="([^"]+)"', h1.group(1))
        title = text(re.sub(r'<span class="deckicon">.*?</span>', "", h1.group(1)))
        sub = re.search(r'class="chap-sub">(.*?)</p>', body, re.S)
        head_end = body.find("</header>")
        first = re.search(r"<p>(.*?)</p>", body[head_end:], re.S)
        secs = [text(h) for h in re.findall(r'<h2 id="[^"]+">(?:<span class="secnum">[^<]*</span>)?(.*?)</h2>', body, re.S)]
        kick = re.search(r'class="chap-kicker">(.*?)</div>', body, re.S)
        ch = {"id": sid, "kicker": text(kick.group(1)) if kick else "", "title": title, "sub": text(sub.group(1)) if sub else "",
              "lede": lede(first.group(1)) if first else "", "sections": secs[:8], "deck": deck.group(1) if deck else None}
        if sid.startswith("app"):
            apps.append(ch)
        elif cur is not None:
            cur["chapters"].append(ch)
    return {"parts": parts, "appendices": apps}


def main():
    local = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
    for b in BOOKS:
        if b["slug"] in local:
            src = Path(local[b["slug"]]).read_text()
        elif b["read"]:
            src = urllib.request.urlopen(b["read"], timeout=60).read().decode()
        else:
            print(f"{b['slug']}: kept the existing contents file (no source given)")
            continue
        c = parse(src)
        if b["status"] != "online":           # not published yet: no links into it
            for p in c["parts"]:
                for ch in p["chapters"]:
                    ch["deck"] = None
            for ch in c["appendices"]:
                ch["deck"] = None
        (OUT / f"{b['slug']}-contents.json").write_text(json.dumps(c, indent=1, ensure_ascii=False))
        n = sum(len(p["chapters"]) for p in c["parts"])
        print(f"{b['slug']}: {len(c['parts'])} parts, {n} chapters, {len(c['appendices'])} appendices")


if __name__ == "__main__":
    main()
