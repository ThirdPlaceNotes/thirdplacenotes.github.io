# Third Place Notes

Source for the Third Place Notes blog by Howl Provenance, served free by GitHub Pages from the `docs/` folder.

## How it's laid out

- `content/posts/` holds published posts, one Markdown file each, with a short header (title, date, section, summary, pdf, status).
- `content/pages/home.md` is the text of the home page.
- `content/sections.md` lists the three sections (Analysis, Model UN, Political Provenance) and their blurbs.
- `content/drafts/` holds posts waiting for approval. It is never committed, so drafts stay private.
- `assets/` has the stylesheet, Amiri fonts, favicon, and the PDF downloads.
- `docs/` is the built site. Don't edit it by hand; run the build.
- `tools/pdf2md.py` turns an essay PDF in the house format into a Markdown post.

## Publishing a new post

1. Put the draft in `content/drafts/<slug>.md` with `status: draft` (and its PDF beside it, if there is one).
2. Run `python3 build.py --preview` and review the result in `preview/`.
3. Once it's approved, move the `.md` into `content/posts/`, set `status: published`, move the PDF into `assets/pdf/`, run `python3 build.py`, and commit. GitHub Pages updates within a minute or two.

Requires Python 3 and `pip install markdown` (plus `pymupdf` for the PDF converter).
