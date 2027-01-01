#!/usr/bin/env python3
"""Build index.html for dalpozz.github.io from the CV Markdown. No dependencies.

Usage (from the repo root):
    python3 tools/build_site.py [--cv-dir ~/Documents/HR/CV/markdown]

Inputs:
    cv.md                     CV content, the single source for CV and site
                              (site uses public mode: only linked contact items)
    <cv-dir>/build.py         CV Markdown converter, reused here
    <cv-dir>/cv-public.pdf    copied to static/pdf/DalPozzoloAndreaCV.pdf if present
                              (<cv-dir>/cv.md is a symlink to this repo's cv.md)
    content/publications.md   publication list (format documented in the file)
    tools/template.html       page template with {{placeholders}}

Output:
    index.html                the whole site (styles in static/site.css)
"""
import argparse
import datetime as dt
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CV_DIR = Path("~/Documents/HR/CV/markdown").expanduser()

# CV sections used on the site. Anything else in cv.md is ignored.
SKILL_GROUPS = ["Gen AI", "IT Skills", "ML Libraries", "Soft Skills"]


def load_cv_tools(cv_dir: Path):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(cv_dir))
    import build  # the CV's converter: inline(), convert(), public_contact()
    return build


def split_sections(body: str) -> dict:
    """Map section title -> inner HTML, from build.convert() output."""
    sections = {}
    for chunk in body.split("<section><h2>")[1:]:
        name, _, content = chunk.partition('</h2><div class="content">')
        content = content.rstrip()
        assert content.endswith("</div></section>"), name
        sections[html.unescape(re.sub(r"<[^>]+>", "", name))] = content[: -len("</div></section>")].strip()
    return sections


def chips(paragraph_html: str) -> str:
    text = re.sub(r"^<p>|</p>$", "", paragraph_html.strip()).rstrip(".")
    items = [i.strip() for i in text.split(",") if i.strip()]
    return '<ul class="chips">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def publications(inline, path: Path) -> str:
    md = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    out = []
    for line in md.splitlines():
        line = line.strip()
        if line.startswith("## "):
            if out:
                out.append("</ol>")
            out.append(f"<h3>{inline(line[3:])}</h3><ol class=\"pubs\">")
        elif line.startswith("- "):
            fields = [f.strip() for f in line[2:].rstrip(" |").split(" | ")] + ["", "", ""]
            title, authors, venue, links = fields[:4]
            link_html = re.sub(r"<a ", '<a class="tag" ', inline(links)) if links else ""
            out.append(
                f'<li><span class="pub-title">{inline(title)}</span>'
                f'<span class="pub-authors">{inline(authors)}</span>'
                f'<span class="pub-venue">{inline(venue)}</span>'
                + (f'<span class="pub-links">{link_html}</span>' if link_html else "")
                + "</li>"
            )
    if out:
        out.append("</ol>")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cv-dir", type=Path, default=DEFAULT_CV_DIR)
    args = ap.parse_args()
    cv_dir = args.cv_dir.expanduser().resolve()
    cv = load_cv_tools(cv_dir)

    cv_md = ROOT / "cv.md"
    md = re.sub(r"<!--.*?-->", "", cv_md.read_text(encoding="utf-8"), flags=re.S)
    title, _, body = cv.convert(cv.public_contact(md))
    s = split_sections(body)

    missing = [k for k in ["Summary", "Achievements", "Work Experience", "Education", *SKILL_GROUPS] if k not in s]
    if missing:
        sys.exit(f"cv.md is missing sections: {', '.join(missing)}")

    skills = "\n".join(
        f'<div class="skill-group"><h3>{html.escape(g)}</h3>{chips(s[g])}</div>' for g in SKILL_GROUPS
    )
    education = s["Education"]
    if "Collaborations" in s:
        education += '\n<h3 class="sub">Research visits</h3>\n' + s["Collaborations"]
    languages = f'<div class="languages">{s["Languages"]}</div>' if "Languages" in s else ""

    page = (ROOT / "tools" / "template.html").read_text(encoding="utf-8")
    values = {
        "name": cv.inline(title),
        "summary": s["Summary"],
        "highlights": s["Achievements"],
        "experience": s["Work Experience"],
        "skills": skills,
        "languages": languages,
        "education": education,
        "publications": publications(cv.inline, ROOT / "content" / "publications.md"),
        "year": str(dt.date.today().year),
        "updated": dt.date.today().strftime("%B %Y"),
    }
    for key, value in values.items():
        page = page.replace("{{" + key + "}}", value)
    leftover = re.findall(r"\{\{\w+\}\}", page)
    if leftover:
        sys.exit(f"unfilled placeholders: {leftover}")
    (ROOT / "index.html").write_text(page, encoding="utf-8")
    print(f"wrote {ROOT / 'index.html'}")

    pdf = cv_dir / "cv-public.pdf"
    if pdf.exists():
        if pdf.stat().st_mtime < cv_md.stat().st_mtime:
            print("warning: cv-public.pdf is older than cv.md; run `python3 build.py --public --pdf` in the CV folder")
        shutil.copyfile(pdf, ROOT / "static" / "pdf" / "DalPozzoloAndreaCV.pdf")
        print("copied cv-public.pdf -> static/pdf/DalPozzoloAndreaCV.pdf")
    else:
        print("warning: no cv-public.pdf found; the CV download was not updated")


if __name__ == "__main__":
    main()
