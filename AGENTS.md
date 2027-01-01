# AGENTS.md

How AI coding agents should work on this repo: Andrea Dal Pozzolo's website and CV. For people, see `README.md`, which has the full build steps and the Markdown reference.

## What this is

```
cv.md ──tools/build_site.py──> index.html + static/pdf/DalPozzoloAndreaCV.pdf   (public)
  └────cv/build.py --pdf─────> <private folder>/cv.pdf                          (application CV)
```

- `cv.md` is the single source for the CV and the website.
- The private folder is, first match wins: `$CV_PRIVATE_DIR`, then the repo's git-ignored `private/`, then `~/Documents/HR/CV/private`. It holds `private.env`, the photo and the application CV output.
- Cover letters are built with `cv/build_letter.py` and live outside the repo.

## Build and verify

```bash
python3 tools/build_site.py      # website + public CV PDF (no private files needed)
python3 cv/build.py --pdf        # application CV (needs the private folder)
```

- Run the website build after every change to `cv.md`, `content/`, `tools/`, `cv/` or `static/site.css`.
- Check the result instead of assuming it worked:
  - Render the PDF (`sips -s format png <pdf> --out /tmp/p1.png` on macOS) and look at it. Check that dates are right-aligned, no `###` entry is split across a page break, and the footer reads "Page X of Y". In the application CV, also check the photo is top right.
  - Confirm hidden text is absent: `grep -c "<hidden text>" index.html build/cv-public.html` should return 0.
  - Confirm `index.html` contains no private values.

## Rules

1. **Privacy first.** This repo is **public**, and so is everything in `cv.md`, including commented-out text.
   - Never write a phone number, street address or other private value into any file in the repo. In `cv.md`, use a `{{name}}` placeholder and tell the user to add `name=value` to `private.env`.
   - Private files (`private.env`, the photo, the application `cv.pdf`/`cv.html`, cover letters) go only in the private folder. Inside the repo, that means `private/`, which is git-ignored. Never commit them, never use `git add -f` on them, and never print `private.env` in full in chat.
   - Before committing, run `git status` and make sure nothing private is listed.
   - Only the public CV is published.
2. **Change content in `cv.md` only.** `index.html` and all PDFs are generated: edit `cv.md`, `content/publications.md` or `tools/template.html`, then rebuild.
3. **Hide instead of deleting.** When asked to remove a job, bullet or section from the CV, wrap it in `<!-- ... -->` unless the user explicitly says to delete it. To hide a whole job, wrap from its `###` line to the line before the next `###` or `##`. Remind the user that hidden text is still public on GitHub.
4. **Don't reword content without being asked.** It's the user's CV. Fix obvious typos and mention each one; suggest other changes instead of making them.
5. **Keep to the Markdown subset** in `README.md`. If you need more syntax, extend `cv/build.py` and update its docstring and the README in the same change.
6. **Keep the CV PDF at 2 A4 pages.** If an edit makes it longer, tell the user.
7. **Don't rename the `##` sections** that `tools/build_site.py` reads (listed in the README) without updating the script.
8. **Ask before pushing.** Pushing `master` publishes the site immediately. Commit as `Andrea Dal Pozzolo <dalpozz@gmail.com>`, because the machine's global git identity is a work account.

## Style conventions in `cv.md`

- **Dates:** `Mon YYYY – Mon YYYY`, with an en dash (`–`) and spaces around it. Use `Since Mon YYYY` for the current role.
- **Separators:** `•` between items on the contact line and the languages line.
- **Order:** newest first.
- **Several roles at one employer:** several `####` lines under one `###`.

## Structure notes

- `cv/build.py` wraps each `###` block in `<div class="entry">` and each `##` block in `<section>`. Both `cv/style.css` and `tools/build_site.py` rely on this.
- `tools/build_site.py` replaces the site PDF only when its content changed, ignoring Chrome's timestamps, so rebuilding doesn't create spurious diffs.
