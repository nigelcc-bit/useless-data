"""Turns downloaded source pages into plain text and keyword excerpts for the coders.

Excerpts are mechanical: every paragraph that mentions capital expenditure or its synonyms, plus
one paragraph either side. No price, return or news text is included (for third-party transcript
pages only the paragraphs between the first 'Operator' line and the end of the call are read).

    python -m src.docs_text
"""
from __future__ import annotations

import html
import re

from .config import DATA

DOCS = DATA / "raw" / "docs"
KEY = re.compile(r"capital expend|cap(?:ital)? ?ex\b|capex|capital invest|capital intens|purchases? of property|"
                 r"technical infrastructure|finance lease|property and equipment|infrastructure invest|invest in infrastructure", re.I)


def to_text(raw: str) -> str:
    t = re.sub(r"(?is)<(script|style|noscript).*?</\1>", "", raw)
    t = re.sub(r"(?i)</(p|div|h\d|li|tr)>|<br[^>]*>", "\n", t)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t)).replace("\xa0", " ")
    return "\n".join(x for x in (re.sub(r"\s+", " ", l).strip() for l in t.split("\n")) if x)


def excerpt(txt: str) -> str:
    L = txt.split("\n")
    hit = {j for i, l in enumerate(L) if KEY.search(l) for j in (i - 1, i, i + 1) if 0 <= j < len(L)}
    out, prev = [], None
    for i in sorted(hit):
        if prev is not None and i != prev + 1:
            out.append("[...]")
        out.append(L[i])
        prev = i
    return "\n".join(out)


def main():
    (DATA / "raw" / "excerpts").mkdir(exist_ok=True)
    for f in sorted(DOCS.glob("*.html")):
        t = to_text(f.read_text(encoding="utf8", errors="ignore"))
        url = f.with_suffix(".url").read_text() if f.with_suffix(".url").exists() else ""
        if "insidermonkey.com" in url:
            i, j = 0, -1
            t = t[max(i, 0):j if j > i else None]
        if "fool.com" in url:
            i = t.find("Full Conference Call Transcript")
            i = i if i >= 0 else t.find("Prepared Remarks:\n")
            i = i if i >= 0 else t.find("Operator")
            t = t[max(i, 0):]
            j = max(t.find("\nCall participants"), t.find("\nDuration:"), t.find("\nThis article is a transcript"))
            t = t[:j] if j > 0 else t
        f.with_suffix(".txt").write_text(t, encoding="utf8")
        e = excerpt(t)
        (DATA / "raw" / "excerpts" / (f.stem + ".txt")).write_text(e, encoding="utf8")
        print(f"{f.stem:32s} {len(t):7d} {len(e):6d} hits {len(KEY.findall(t))}")


if __name__ == "__main__":
    main()
