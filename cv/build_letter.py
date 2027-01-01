#!/usr/bin/env python3
"""Build a cover letter PDF from Markdown, in the same style as the CV.

Usage:
    python3 cv/build_letter.py path/to/letter.md     # -> path/to/letter.pdf

Keep letters outside the repo or in its git-ignored private/ folder (they
contain your phone number), e.g. ~/Documents/HR/CV/application/<job>/.
The PDF is written next to the .md.
Styling and fonts come from this folder (letter.css, fonts/).

Letter Markdown: blocks separated by blank lines become paragraphs; line breaks
inside a block are kept. The first block (name + contact) is the letterhead.
Inline **bold**, *italic* and [links](url) work as in cv.md.
"""
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True  # don't leave a __pycache__ folder behind
from build import ROOT, inline, print_pdf  # noqa: E402  (same formatting as the CV)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1]).expanduser().resolve()
    if ROOT in src.parents and (ROOT / "private") not in src.parents:
        sys.exit("keep cover letters outside the repo or in its git-ignored private/ folder: they contain private contact details")
    md = re.sub(r"<!--.*?-->", "", src.read_text(encoding="utf-8"), flags=re.S)
    blocks = [b.strip() for b in re.split(r"\n\s*\n", md) if b.strip()]

    head, *rest = blocks
    name, *contact = head.splitlines()
    html_blocks = [
        f'<header><div class="name">{inline(name)}</div>'
        f'<div class="contact">{"<br>".join(inline(l) for l in contact)}</div></header>'
    ]
    for b in rest:
        # A block that is entirely bold (e.g. the subject line) is not justified.
        cls = ' class="subject"' if re.fullmatch(r"\*\*[^*]+\*\*", b) else ""
        html_blocks.append(f"<p{cls}>" + "<br>".join(inline(l) for l in b.splitlines()) + "</p>")

    out_pdf = src.with_suffix(".pdf")
    tmp = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    tmp.close()
    out_html = Path(tmp.name)
    out_html.write_text(
        f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{re.sub(r"<[^>]+>", "", inline(name))} - Cover letter</title>
<link rel="stylesheet" href="{(HERE / "letter.css").as_uri()}"></head>
<body><main>
{chr(10).join(html_blocks)}
</main></body></html>
""",
        encoding="utf-8",
    )
    try:
        print_pdf(out_html, out_pdf)
    finally:
        out_html.unlink()
    print(f"wrote {out_pdf}")


if __name__ == "__main__":
    main()
