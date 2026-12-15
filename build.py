#!/usr/bin/env python3
"""Build the Third Place Notes site into docs/ (served by GitHub Pages).

Usage:
    python3 build.py              # build the public site (published posts only)
    python3 build.py --preview    # also build posts marked "status: draft"
                                  # into preview/ for review before publishing

Published posts live in content/posts/<slug>.md. Drafts live in
content/drafts/ (never committed: see .gitignore), with their PDFs beside them. Each starts with a header block:

    ---
    title: First line of title | Second line of title
    date: 2026-12-15
    date_display: December 15, 2026
    section: analysis            (analysis, model-un, or political-provenance)
    summary: One or two sentences shown on the listing pages.
    pdf: my-post.pdf             (optional; assets/pdf/ when published)
    status: draft                (draft = hidden; published = live)
    ---

Requires: pip install markdown
"""
import html
import re
import shutil
import sys
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
SITE_NAME = "Third Place Notes"
AUTHOR = "Howl Provenance"


def read_post(path):
    text = path.read_text(encoding="utf-8")
    _, header, body = text.split("---\n", 2)
    meta = {}
    for line in header.strip().splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    meta["slug"] = path.stem
    meta["body"] = body
    meta.setdefault("status", "draft")
    return meta


def read_sections():
    sections = []
    for line in (CONTENT / "sections.md").read_text(encoding="utf-8").strip().splitlines():
        key, name, url, blurb = [p.strip() for p in line.split("|")]
        sections.append(dict(key=key, name=name, url=url, blurb=blurb))
    return sections


URL_RE = re.compile(r"(?<![\w/\"'>])((?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}/[^\s<]*[^\s<.,;)])", re.I)


def link_urls(fragment):
    def repl(m):
        url = m.group(1)
        href = url if url.startswith("http") else "https://" + url
        return f'<a href="{html.escape(href, quote=True)}">{url}</a>'
    return URL_RE.sub(repl, fragment)


def render_markdown(text):
    return markdown.markdown(text, extensions=["attr_list", "sane_lists"], output_format="html5")


def render_post_body(body):
    out = render_markdown(body)
    marker = '<h2 class="works-cited">'
    if marker in out:
        main, works = out.split(marker, 1)
        out = main + '<section class="works-cited">' + marker + link_urls(works) + "</section>"
    return out


def title_html(title):
    parts = [html.escape(p.strip()) for p in title.split("|")]
    return ' <br class="wide">'.join(parts)


def plain_title(title):
    return " ".join(p.strip() for p in title.split("|"))


def page(rel, title, body, sections, active="", description=""):
    """Wrap body in the site shell. rel is the path prefix back to the site root."""
    def nav_link(url, name, key):
        cls = ' class="active"' if key == active else ""
        return f'<a href="{rel}{url.lstrip("/")}"{cls}>{name}</a>'

    blog_sections = [s for s in sections if s["key"] != "political-provenance"]
    dropdown = "".join(nav_link(s["url"], s["name"], s["key"]) for s in blog_sections)
    pp = next(s for s in sections if s["key"] == "political-provenance")
    blogs_active = ' active' if active in ("blogs",) or active in [s["key"] for s in blog_sections] else ""
    desc = html.escape(description or f"{SITE_NAME}, essays and notes by {AUTHOR}.", quote=True)
    full_title = f"{html.escape(title)} | {SITE_NAME}" if title != SITE_NAME else SITE_NAME
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{desc}">
<meta property="og:site_name" content="{SITE_NAME}">
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/style.css">
</head>
<body>
<header class="site-header">
  <div class="bar">
    <a class="wordmark" href="{rel}">{SITE_NAME}</a>
    <nav class="site-nav" aria-label="Main">
      {nav_link("/", "Home", "home")}
      <div class="dropdown">
        <a href="{rel}blogs/" class="{blogs_active.strip()}">Blogs</a>
        <div class="dropdown-menu">{dropdown}</div>
      </div>
      {nav_link(pp["url"], pp["name"], pp["key"])}
    </nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <p>{SITE_NAME} &middot; written by {AUTHOR}</p>
  <p><a href="mailto:Howlprovenence@gmail.com">Howlprovenence@gmail.com</a></p>
</footer>
</body>
</html>
"""


def post_card(rel, p, sections):
    sec = next((s for s in sections if s["key"] == p["section"]), None)
    label = f'<span class="card-section">{sec["name"]}</span> &middot; ' if sec else ""
    return f"""<article class="card">
  <p class="card-meta">{label}{html.escape(p['date_display'])}</p>
  <h3><a href="{rel}posts/{p['slug']}/">{html.escape(plain_title(p['title']))}</a></h3>
  <p>{html.escape(p.get('summary', ''))}</p>
</article>"""


def write(out_dir, rel_path, content):
    path = out_dir / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build(out_dir, include_drafts=False):
    sections = read_sections()
    posts = [read_post(p) for p in sorted((CONTENT / "posts").glob("*.md"))]
    if include_drafts:
        drafts_dir = CONTENT / "drafts"
        posts += [read_post(p) for p in sorted(drafts_dir.glob("*.md"))] if drafts_dir.exists() else []
    live = [p for p in posts if p["status"] == "published" or (include_drafts and p["status"] == "draft")]
    live.sort(key=lambda p: p["date"], reverse=True)

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    shutil.copytree(ROOT / "assets", out_dir / "assets")
    if include_drafts and (CONTENT / "drafts").exists():
        for f in (CONTENT / "drafts").glob("*.pdf"):
            shutil.copy(f, out_dir / "assets" / "pdf" / f.name)
    # Only ship PDFs that belong to live posts.
    keep = {p.get("pdf") for p in live if p.get("pdf")}
    for f in (out_dir / "assets" / "pdf").glob("*"):
        if f.name not in keep:
            f.unlink()

    # Home
    about = render_markdown((CONTENT / "pages" / "home.md").read_text(encoding="utf-8"))
    recent = "".join(post_card("", p, sections) for p in live[:3])
    home = f"""<section class="hero">
  <h1>{SITE_NAME}</h1>
  <p class="tagline">Questions, research, and observations from the third place, by {AUTHOR}.</p>
</section>
<div class="page prose home">
{about}
</div>
<section class="page recent">
  <h2>Recent writing</h2>
  <div class="cards">{recent}</div>
</section>"""
    write(out_dir, "index.html", page("", SITE_NAME, home, sections, "home"))

    # Blogs index
    cards = "".join(
        f"""<article class="card section-card">
  <h3><a href="../{s['url'].lstrip('/')}">{s['name']}</a></h3>
  <p>{html.escape(s['blurb'])}</p>
</article>""" for s in sections)
    blogs = f"""<section class="hero small"><h1>Blogs</h1></section>
<div class="page"><div class="cards">{cards}</div></div>"""
    write(out_dir, "blogs/index.html", page("../", "Blogs", blogs, sections, "blogs"))

    # Section listings
    for s in sections:
        depth = s["url"].strip("/").count("/") + 1
        rel = "../" * depth
        items = [p for p in live if p["section"] == s["key"]]
        listing = "".join(post_card(rel, p, sections) for p in items) or \
            '<p class="empty">The first posts in this section are on the way.</p>'
        body = f"""<section class="hero small"><h1>{s['name']}</h1><p class="tagline">{html.escape(s['blurb'])}</p></section>
<div class="page"><div class="cards list">{listing}</div></div>"""
        write(out_dir, s["url"].strip("/") + "/index.html", page(rel, s["name"], body, sections, s["key"]))

    # Posts
    for p in live:
        rel = "../../"
        sec = next((s for s in sections if s["key"] == p["section"]), None)
        pdf = ""
        if p.get("pdf"):
            pdf = f'<p class="download"><a href="{rel}assets/pdf/{p["pdf"]}" download>Download PDF</a></p>'
        draft = '<p class="draft-banner">Draft preview: not published yet</p>' if p["status"] == "draft" else ""
        crumb = f'<p class="crumb"><a href="{rel}{sec["url"].lstrip("/")}">{sec["name"]}</a></p>' if sec else ""
        body = f"""<article class="essay">
{draft}{crumb}
<h1 class="essay-title">{title_html(p['title'])}</h1>
<p class="byline">By {AUTHOR}</p>
<p class="date">{html.escape(p['date_display'])}</p>
{pdf}
<div class="essay-body">
{render_post_body(p['body'])}
</div>
</article>"""
        write(out_dir, f"posts/{p['slug']}/index.html",
              page(rel, plain_title(p["title"]), body, sections, p["section"], p.get("summary", "")))

    write(out_dir, ".nojekyll", "")
    write(out_dir, "404.html", page("/", "Page not found",
          '<section class="hero small"><h1>Page not found</h1><p class="tagline"><a href="/">Back to the home page</a></p></section>',
          sections))
    if include_drafts:
        explicit_index_links(out_dir)
    print(f"Built {len(live)} posts into {out_dir.relative_to(ROOT)}/")


def explicit_index_links(out_dir):
    """Preview hosts may not serve folder/index.html for folder/, so spell it out."""
    pat = re.compile(r'href="((?:\.\./)*[\w./-]*/|)"')
    for f in out_dir.rglob("*.html"):
        text = f.read_text(encoding="utf-8")
        text = pat.sub(lambda m: f'href="{m.group(1)}index.html"', text)
        f.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        build(ROOT / "preview", include_drafts=True)
    else:
        build(ROOT / "docs")
