#!/usr/bin/env python3
"""Build the CV from cv.md (repo root) as HTML and PDF. No dependencies.

Usage (from anywhere):
    python3 cv/build.py --pdf            # application CV (phone, address, photo)
                                         #   -> <private>/cv.html and cv.pdf
    python3 cv/build.py --public --pdf   # public CV (email + website only)
                                         #   -> build/cv-public.html and .pdf
                                         # (tools/build_site.py does this for you)

Private folder, first match wins:
    1. $CV_PRIVATE_DIR
    2. <repo>/private/         (git-ignored; handy on a second computer)
    3. ~/Documents/HR/CV/private
It holds private.env (values for {{placeholders}}), the photo, and the
application CV output. The build refuses any other location inside the repo,
so private output can't land where git would pick it up.
The public build needs no private folder.

Markdown conventions understood (a deliberately small subset):
    # Name                       -> page title
    lines after the title        -> contact block (end lines with 2 spaces for <br>)
    ## Section                   -> left-column section label
    ### Organisation, Place      -> entry heading
    #### Role | Date             -> role line, date right-aligned (split on LAST " | ")
    - item                       -> bullet list
    blank-line separated text    -> paragraph
    inline: [text](url), ![alt](image.jpg), **bold**, *italic*
    ![alt](photo) in the contact block -> photo, top-right (file in the private folder)
    <!-- ... -->                 -> comment, removed (use it to hide content)
    {{name}}                     -> value from <private>/private.env. Filled in for
                                    the application CV; dropped by --public, because
                                    the public contact block keeps only linked items.
"""
import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # <repo>/cv
ROOT = HERE.parent                              # <repo>
SRC = ROOT / "cv.md"
BUILD = ROOT / "build"                          # git-ignored public output
REPO_PRIVATE = ROOT / "private"                 # git-ignored


def private_dir() -> Path:
    if os.environ.get("CV_PRIVATE_DIR"):
        d = Path(os.environ["CV_PRIVATE_DIR"]).expanduser().resolve()
    elif REPO_PRIVATE.is_dir():
        d = REPO_PRIVATE
    else:
        d = Path("~/Documents/HR/CV/private").expanduser()
    inside_repo = d == ROOT or ROOT in d.parents
    if inside_repo and not (d == REPO_PRIVATE or REPO_PRIVATE in d.parents):
        sys.exit(f"private folder {d} is inside the repo: use {REPO_PRIVATE} (git-ignored) or a folder outside the repo")
    return d


PRIVATE_DIR = private_dir()


def inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*", r"<em>\1</em>", text)
    text = re.sub(
        r"!\[([^\]]*)\]\(([^)\s]+)\)",
        lambda m: f'<img src="{html.escape(m.group(2))}" alt="{html.escape(m.group(1))}">',
        text,
    )
    text = re.sub(
        r"(?<!src=\")\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>',
        text,
    )
    return text


def paragraph(lines):
    parts = []
    for i, line in enumerate(lines):
        br = line.endswith("  ") and i < len(lines) - 1
        parts.append(inline(line.strip()) + ("<br>" if br else ""))
    return "<p>" + "\n".join(parts) + "</p>"




def fill_private(md: str) -> str:
    """Replace {{name}} placeholders with values from private.env."""
    names = set(re.findall(r"\{\{(\w+)\}\}", md))
    if not names:
        return md
    private = PRIVATE_DIR / "private.env"
    if not private.exists():
        sys.exit(f"{private} not found: it holds {', '.join(sorted(names))} for cv.md "
                 "(see 'Private folder' at the top of cv/build.py)")
    values = {}
    for line in private.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.lstrip().startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            values[key.strip()] = value.strip()
    missing = sorted(names - values.keys())
    if missing:
        sys.exit(f"private.env has no value for: {', '.join(missing)}")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], md)


def public_contact(md: str) -> str:
    """Keep only linked items (e.g. email, website) in the contact block."""
    head, sep, rest = md.partition("\n## ")
    lines, kept = head.splitlines(), []
    link = re.compile(r"(?<!!)\[[^\]]+\]\([^)\s]+\)")
    for line in lines:
        if line.startswith("# ") or not line.strip():
            kept.append(line)
            continue
        parts = [p.strip() for p in line.split("•") if link.search(p)]
        if parts:
            kept.append(" • ".join(parts))
    return "\n".join(kept) + sep + rest


def convert(md: str):
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)
    title, header, body = "", [], []
    target = header
    para, items = [], []
    in_section = False
    in_entry = False

    def flush():
        if para:
            target.append(paragraph(para))
            para.clear()
        if items:
            target.append("<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in md.splitlines():
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        if stripped.startswith("- "):
            if para:
                flush()
            items.append(stripped[2:])
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            flush()
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                title = text
            elif level == 2:
                target = body
                if in_entry:
                    body.append("</div>")
                    in_entry = False
                if in_section:
                    body.append("</div></section>")
                body.append(f'<section><h2>{inline(text)}</h2><div class="content">')
                in_section = True
            elif level == 3:
                if in_entry:
                    target.append("</div>")
                target.append(f'<div class="entry"><h3>{inline(text)}</h3>')
                in_entry = True
            else:
                role, sep, date = text.rpartition(" | ")
                if not sep:
                    role, date = text, ""
                target.append(
                    f'<h4><span class="role">{inline(role)}</span>'
                    f'<span class="date">{inline(date)}</span></h4>'
                )
            continue
        if items:
            flush()
        para.append(line)
    flush()
    if in_entry:
        body.append("</div>")
    if in_section:
        body.append("</div></section>")
    return title, "\n".join(header), "\n".join(body)


def find_chrome():
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        *(shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome")),
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    """Print an HTML file to PDF with headless Chrome/Chromium."""
    chrome = find_chrome()
    if not chrome:
        sys.exit(f"Chrome/Chromium not found: open {html_path} in a browser and print to PDF instead.")
    subprocess.run(
        [chrome, "--headless", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, capture_output=True,
    )


def build(public: bool, pdf: bool):
    """Build the CV; returns (html_path, pdf_path or None)."""
    md = re.sub(r"<!--.*?-->", "", SRC.read_text(encoding="utf-8"), flags=re.S)
    if public:
        md = public_contact(md)
        out_dir, name, base = BUILD, "cv-public", ""
    else:
        md = fill_private(md)
        out_dir, name = PRIVATE_DIR, "cv"
        if not out_dir.is_dir():
            sys.exit(f"private folder {out_dir} not found (see \"Private folder\" at the top of cv/build.py)")
        base = f'<base href="{out_dir.as_uri()}/">\n'  # photo path resolves in the private folder
    if re.search(r"\{\{\w+\}\}", md):
        sys.exit("unfilled {{placeholder}} left in the CV")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_html, out_pdf = out_dir / f"{name}.html", out_dir / f"{name}.pdf"

    title, header, body = convert(md)
    plain_title = re.sub(r"<[^>]+>", "", inline(title))
    out_html.write_text(
        f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{base}<title>{plain_title} - CV</title>
<link rel="stylesheet" href="{(HERE / 'style.css').as_uri()}">
</head>
<body>
<main>
<header>
<h1>{inline(title)}</h1>
{header}
</header>
{body}
</main>
</body>
</html>
""",
        encoding="utf-8",
    )
    if not pdf:
        return out_html, None
    print_pdf(out_html, out_pdf)
    return out_html, out_pdf


def main():
    out_html, out_pdf = build(public="--public" in sys.argv, pdf="--pdf" in sys.argv)
    print(f"wrote {out_html}")
    if out_pdf:
        print(f"wrote {out_pdf}")


if __name__ == "__main__":
    main()
