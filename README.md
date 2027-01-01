# dalpozz.github.io

Personal website of Andrea Dal Pozzolo, and the source of his CV.

The site is one static page served by GitHub Pages (no Jekyll, see `.nojekyll`). It is generated from `cv.md`, the same file the PDF CV is built from, so the website and the CV always say the same thing.

## How it fits together

```
cv.md  (this repo: the single source)
 │
 ├── ~/Documents/HR/CV/markdown/build.py ──> cv.pdf         CV for applications (phone, address, photo)
 │                                      └──> cv-public.pdf  public CV (email + website only)
 │
 └── tools/build_site.py ──> index.html                      the website (public contact details only)
                        └──> static/pdf/DalPozzoloAndreaCV.pdf  (copy of cv-public.pdf)
```

- `cv.md` lives in this repo. `~/Documents/HR/CV/markdown/cv.md` is a **symlink** to it, so editing either path edits the same file.
- The CV build tools (`build.py`, `style.css`, fonts, photo) stay in `~/Documents/HR/CV/markdown/`. They are not in this repo.
- `cv.md` is public on GitHub, including any commented-out text. Private values are **not** in it: the contact block uses placeholders (`{{phone}}`, `{{address}}`) that `build.py --pdf` fills in from `~/Documents/HR/CV/markdown/private.env`, a local file that is never committed. The public builds (website, public PDF) don't need that file; they drop the placeholders.
- To add another private value, put `{{name}}` in `cv.md` and `name=value` in `private.env`. Never write the real value in `cv.md`.

## Update the CV and the website

Do all three steps every time, so the PDF, the public PDF and the website stay aligned.

1. **Edit** `cv.md` (in this repo, or through the symlink in the CV folder).
2. **Build the CVs**, from the CV folder:
   ```bash
   cd ~/Documents/HR/CV/markdown
   python3 build.py --pdf            # cv.pdf: the CV for applications (needs private.env)
   python3 build.py --public --pdf   # cv-public.pdf: the copy for the website
   ```
3. **Build the website**, from this repo:
   ```bash
   cd ~/Repo/dalpozz.github.io
   python3 tools/build_site.py       # index.html + copies cv-public.pdf into static/pdf/
   ```
   It warns if `cv-public.pdf` is older than `cv.md`, which means step 2 was skipped.

Then check and publish:

```bash
open index.html                  # look at the page
git add cv.md index.html static/pdf/DalPozzoloAndreaCV.pdf
git commit -m "Update CV"
git push origin master           # GitHub Pages publishes within a minute or two
```

### Which changes need which step

| You changed | Rebuild |
|---|---|
| `cv.md` | Steps 2 and 3 |
| `content/publications.md` | Step 3 only (publications are not in the CV PDF) |
| `tools/template.html` or `static/site.css` | Step 3 only |
| CV look (`style.css` in the CV folder) | Step 2, then step 3 to copy the new public PDF |

## What the website takes from `cv.md`

`tools/build_site.py` reads these `##` sections by name. Renaming one breaks the build with a clear error.

| `cv.md` section | Website |
|---|---|
| `Summary` | About |
| `Achievements` | About → Highlights |
| `Work Experience` | Experience timeline |
| `Gen AI`, `IT Skills`, `ML Libraries`, `Soft Skills` | Skills (comma-separated items become tags) |
| `Languages` | Under Skills (optional) |
| `Education` | Education |
| `Collaborations` | Education → Research visits (optional) |

Everything else in `cv.md` (e.g. `Publications`) is ignored by the website. The website's publication list comes from `content/publications.md`, which has links to papers and slides.

From the contact block, the website keeps only linked items (email, website). The headline, profile buttons (LinkedIn, GitHub, Google Scholar) and page title are in `tools/template.html`.

## Files

| Path | Purpose |
|---|---|
| `cv.md` | CV content: single source for the PDF CV and the website |
| `index.html` | Generated website. Don't edit by hand |
| `tools/build_site.py` | Builds `index.html` from `cv.md` and `content/publications.md` |
| `tools/template.html` | Page layout, headline, profile links |
| `content/publications.md` | Publication list (format described at the top of the file) |
| `static/site.css` | Website styles; light/dark follows the visitor's system setting |
| `static/img/` | Avatar and favicon |
| `static/pdf/` | Public CV and paper PDFs (kept at their old URLs) |
| `404.html`, `robots.txt`, `sitemap.xml` | Plain static files |

## One-time setup on this Mac

Global git settings use the Roche account, so set the personal ones for this repo:

```bash
git config user.name "Andrea Dal Pozzolo"
git config user.email dalpozz@gmail.com
git config credential.helper '!gh auth git-credential'   # push with the active gh account
gh auth switch -u dalpozz                                 # before pushing
```
