#!/usr/bin/env python3
"""Build index.html for dalpozz.github.io from the CV Markdown. No dependencies.

Usage (from anywhere):
    python3 tools/build_site.py           # index.html + public CV PDF
    python3 tools/build_site.py --no-pdf  # index.html only (no Chrome needed)

Inputs (all in the repo; nothing private is needed):
    cv.md                     CV content, the single source for CV and site
                              (public mode: only linked contact items)
    cv/build.py               CV converter and PDF printing, reused here
    content/publications.md   publication list (format documented in the file)
    tools/template.html       page template with {{placeholders}}

Outputs:
    index.html                the whole site (styles in static/site.css)
    static/pdf/DalPozzoloAndreaCV.pdf
                              public CV; replaced only if its content changed
"""
import argparse
import datetime as dt
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_PDF = ROOT / "static" / "pdf" / "DalPozzoloAndreaCV.pdf"

# CV sections used on the site. Anything else in cv.md is ignored.
SKILL_GROUPS = ["Gen AI", "IT Skills", "ML Libraries", "Soft Skills"]


def load_cv_tools():
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "cv"))
    import build  # the CV converter: inline(), convert(), public_contact(), build()
    return build


def pdf_content(path: Path) -> bytes:
    """PDF bytes without the parts Chrome changes on every print (dates, ID)."""
    data = path.read_bytes()
    data = re.sub(rb"/(CreationDate|ModDate)\s*\(D:[^)]*\)", b"", data)
    data = re.sub(rb"<xmp:(CreateDate|ModifyDate|MetadataDate)>[^<]*</xmp:\1>", b"", data)
    return re.sub(rb"/ID\s*\[\s*<[0-9A-Fa-f]*>\s*<[0-9A-Fa-f]*>\s*\]", b"", data)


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
    ap.add_argument("--no-pdf", action="store_true", help="skip rebuilding the public CV PDF")
    args = ap.parse_args()
    cv = load_cv_tools()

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

    if args.no_pdf:
        print("skipped the public CV PDF (--no-pdf): it may not match cv.md")
        return
    _, new_pdf = cv.build(public=True, pdf=True)
    if SITE_PDF.exists() and pdf_content(SITE_PDF) == pdf_content(new_pdf):
        print(f"{SITE_PDF.relative_to(ROOT)} unchanged")
    else:
        shutil.copyfile(new_pdf, SITE_PDF)
        print(f"updated {SITE_PDF.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
