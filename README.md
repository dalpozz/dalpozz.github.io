# dalpozz.github.io

Andrea Dal Pozzolo's website **and** CV, from one source.

- **Website:** one static page served by GitHub Pages (no Jekyll, see `.nojekyll`).
- **CV:** an A4 PDF in two versions: a public one (email and website only) and an application one (adds phone, address and photo).

Both are generated from `cv.md`, so the website and the CV always say the same thing. Everything needed to build the website and the public CV is in this repo. Private details live in a folder outside it.

## Layout

```
cv.md                      CV content: the single source (public on GitHub)
cv/                        CV tools
  build.py                   cv.md -> HTML -> PDF (public or application version)
  build_letter.py            cover letters, same style
  style.css, letter.css      CV and letter styles
  fonts/                     Tinos (Apache 2.0)
tools/
  build_site.py              cv.md -> index.html + public CV PDF
  template.html              page layout, headline, profile links
content/publications.md    publication list for the website
index.html                 generated website (don't edit)
static/                    site.css, avatar, favicon, PDFs (public CV + papers)
build/                     local build output (git-ignored)
```

In the **private folder**, which is never committed. The build uses the first of these that exists:
1. `$CV_PRIVATE_DIR`
2. `private/` inside the repo (git-ignored; handy on a second computer)
3. `~/Documents/HR/CV/private`

The folder holds:

```
private.env                values for {{placeholders}} in cv.md (phone, address)
andrea.jpeg                photo for the application CV
cv.html, cv.pdf            application CV output (written here, never in the repo)
```

Cover letters go in another folder outside the repo too, e.g. `~/Documents/HR/CV/application/<job>/`.

## Requirements

- Python 3 (standard library only)
- Google Chrome or Chromium, to print PDFs (`--no-pdf` builds the website without it)

## Update the CV and the website

1. **Edit `cv.md`.**
2. **Rebuild the website and the public CV** (one command, from anywhere):
   ```bash
   python3 tools/build_site.py
   ```
   It writes `index.html` and replaces `static/pdf/DalPozzoloAndreaCV.pdf` only if the CV's content changed.
3. **Check and publish:**
   ```bash
   open index.html                          # macOS; or open it in any browser
   git add -A && git commit -m "Update CV"
   git push origin master                   # GitHub Pages publishes in a minute or two
   ```
4. **Application CV** (when you need to send one):
   ```bash
   python3 cv/build.py --pdf                # -> <private folder>/cv.pdf
   ```

### Which changes need which build

| You changed | Run |
|---|---|
| `cv.md` | `tools/build_site.py` (and `cv/build.py --pdf` if you need the application CV) |
| `cv/style.css` (CV look) | `tools/build_site.py` for the public PDF; `cv/build.py --pdf` for the application CV |
| `content/publications.md`, `tools/template.html`, `static/site.css` | `tools/build_site.py --no-pdf` is enough |

## Cover letters

Write the letter in Markdown outside the repo (see an existing one for the format), then:

```bash
python3 cv/build_letter.py ~/Documents/HR/CV/application/<job>/cover-letter.md
# -> cover-letter.pdf next to the .md
```

The first block (name, then contact lines) is the letterhead. Blank-line separated blocks are paragraphs; a block that is entirely `**bold**` is the subject line. The script refuses to build a letter inside the repo.

## Private details

`cv.md` is public on GitHub, including commented-out text. It must never contain private values. Instead it uses placeholders:

```markdown
{{phone}} • [dalpozz@gmail.com](mailto:dalpozz@gmail.com) • [http://dalpozz.github.io](http://dalpozz.github.io)
Address: {{address}}
```

- `cv/build.py --pdf` fills them from `private.env` (one `name=value` per line) and stops if the file or a value is missing.
- The public builds drop them: the public contact block keeps only linked items, and the photo is left out too.
- To add a private value: `{{name}}` in `cv.md`, `name=value` in `private.env`.

### Setting up another computer

1. Clone the repo. The website and public CV build straight away.
2. For the application CV, put `private.env` and `andrea.jpeg` in a `private/` folder inside the clone (git ignores it), or in a folder outside the repo with `CV_PRIVATE_DIR` pointing to it. Copy them securely, never through git.
   ```bash
   mkdir private && mv private.env andrea.jpeg private/
   git status    # private/ must not be listed
   ```
   Don't leave them loose in the repo root. The build won't find them there, and it refuses to use the repo root as the private folder.
3. For pushing, set the personal git identity in the clone:
   ```bash
   git config user.name "Andrea Dal Pozzolo"
   git config user.email dalpozz@gmail.com
   git config credential.helper '!gh auth git-credential'   # push with the active gh account
   ```

## Writing `cv.md`

`cv/build.py` understands a small Markdown subset:

| Syntax | Renders as |
|---|---|
| `# Name` | Page title (exactly one) |
| Lines between `#` and the first `##` | Contact block; end a line with two spaces to start a new line |
| `![alt](andrea.jpeg)` in the contact block | Photo, top right (file in the private folder; application CV only) |
| `{{name}}` | Private value from `private.env` (application CV only) |
| `## Section` | Section label (left column in the PDF) |
| `### [Org](url), City, Country` | Entry heading |
| `#### Role \| Date` | Role with the date right-aligned (split on the **last** ` \| `) |
| `- item` | Bullet list |
| Blank-line separated text | Paragraph |
| `**bold**`, `*italic*`, `[text](url)` | Inline formatting |
| `<!-- ... -->` | Hidden from every output, but still public on GitHub |

Lists can't be nested; tables, code blocks and numbered lists aren't supported.

### What the website takes from `cv.md`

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

Other sections (e.g. `Publications`) appear only in the PDF. The website's publication list comes from `content/publications.md`.

## Tweaking the look

- **CV PDF** (`cv/style.css`): `@page` for paper, margins and footer; `--label-width` for the left column; `header img` for the photo; `.entry { break-inside: avoid }` keeps each entry on one page.
- **Website** (`static/site.css`): colours at the top (light and dark); layout per section below.
- **Letters** (`cv/letter.css`).
