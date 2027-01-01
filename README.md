# dalpozz.github.io

Personal website of Andrea Dal Pozzolo: a single static page served by GitHub Pages (no Jekyll, see `.nojekyll`).

`index.html` is generated. Don't edit it by hand.

## Update the site

1. Edit the CV in `~/Documents/HR/CV/markdown/cv.md` and build its public PDF there:
   `python3 build.py --public --pdf`
2. From this repo, regenerate the page (this also copies the public CV PDF into `static/pdf/`):
   `python3 tools/build_site.py`
3. Open `index.html` in a browser to check it, then commit and push `master`.

## Files

| Path | Purpose |
|---|---|
| `tools/build_site.py` | Builds `index.html` from the CV (public contact details only) and `content/publications.md` |
| `tools/template.html` | Page layout, headline and profile links |
| `content/publications.md` | Publication list (format described at the top of the file) |
| `static/site.css` | Styles; light/dark follows the visitor's system setting |
| `static/img/` | Avatar and favicon |
| `static/pdf/` | Public CV and paper PDFs (kept at their old URLs) |
| `404.html`, `robots.txt`, `sitemap.xml` | Plain static files |
