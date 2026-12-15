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
    images: a.jpg, b.jpg         (optional; carousel on the listing page, assets/img/)

The listing page shows the summary under "Key Takeaways". A longer one can go in content/takeaways/<slug>.md.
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
        parts = [p.strip() for p in line.split("|")]
        key, name, url, blurb = parts[:4]
        note = parts[4] if len(parts) > 4 else ""
        sections.append(dict(key=key, name=name, url=url, blurb=blurb, note=note))
    return sections


def read_takeaways(slug):
    f = CONTENT / "takeaways" / f"{slug}.md"
    return render_markdown(f.read_text(encoding="utf-8")) if f.exists() else ""


URL_RE = re.compile(r"(?<![\w/\"'>])((?:https?://)?(?:[a-z0-9-]+\.)+[a-z]{2,}/[^\s<]*[^\s<.,;)])", re.I)


def link_urls(fragment):
    def repl(m):
        url = m.group(1)
        href = url if url.startswith("http") else "https://" + url
        return f'<a href="{html.escape(href, quote=True)}">{url}</a>'
    return URL_RE.sub(repl, fragment)


def render_markdown(text):
    return markdown.markdown(text, extensions=["attr_list", "sane_lists", "tables"], output_format="html5")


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


def banner(rel, name, title, tall=True):
    cls = "banner" if tall else "banner short"
    return f"""<section class="{cls}" style="background-image:url('{rel}assets/img/banner-{name}.svg')">
  <h1>{title}</h1>
</section>"""


def page(rel, title, body, sections, active="", description=""):
    """Wrap body in the site shell. rel is the path prefix back to the site root."""
    def nav_link(url, name, key):
        cls = ' class="active"' if key == active else ""
        return f'<a href="{rel}{url.lstrip("/")}"{cls}>{name}</a>'

    blog_sections = [s for s in sections if s["key"] != "political-provenance"]
    dropdown = "".join(nav_link(s["url"], s["name"], s["key"]) for s in blog_sections)
    pp = next(s for s in sections if s["key"] == "political-provenance")
    blogs_active = "active" if active == "blogs" or active in [s["key"] for s in blog_sections] else ""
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
    <a class="wordmark" href="{rel}"><span class="logo">3</span>{SITE_NAME}</a>
    <button class="menu-toggle" aria-label="Menu" aria-expanded="false"><span></span><span></span><span></span></button>
    <nav class="site-nav" aria-label="Main">
      {nav_link("/", "Home", "home")}
      <div class="dropdown">
        <a href="{rel}blogs/" class="{blogs_active}">Blogs <svg class="chev" viewBox="0 0 12 8" aria-hidden="true"><path d="M1 1l5 5 5-5" fill="none" stroke="currentColor" stroke-width="2"/></svg></a>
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
<script src="{rel}assets/site.js"></script>
</body>
</html>
"""


def carousel(rel, p):
    imgs = [i.strip() for i in p.get("images", "").split(",") if i.strip()]
    if not imgs:
        return ""
    slides = "".join(f'<div class="slide"><img src="{rel}assets/img/{html.escape(i)}" alt="" loading="lazy"></div>' for i in imgs)
    if len(imgs) == 1:
        return f'<div class="carousel single"><div class="track">{slides}</div></div>'
    dots = "".join(f'<button class="dot{" on" if n == 0 else ""}" aria-label="Image {n + 1}"></button>' for n in range(len(imgs)))
    return f"""<div class="carousel">
  <div class="track">{slides}</div>
  <button class="arrow prev" aria-label="Previous image"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.5"/></svg></button>
  <button class="arrow next" aria-label="Next image"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="2.5"/></svg></button>
  <div class="dots">{dots}</div>
</div>"""


def post_row(rel, p):
    take = read_takeaways(p["slug"])
    if not take and p.get("summary"):
        take = f"<p>{html.escape(p['summary'])}</p>"
    pics = carousel(rel, p)
    return f"""<article class="post-row{'' if pics else ' no-pics'}">
  <div class="post-head">
    <div class="post-title">
      <h2>{html.escape(plain_title(p['title']))}</h2>
      <a class="read-btn" href="{rel}posts/{p['slug']}/">Read Here</a>
    </div>
    {pics}
  </div>
  <div class="takeaways"><p class="kt">Key Takeaways:</p>{take}</div>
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
    # An optional "order:" number pins a post's place on its section page.
    live.sort(key=lambda p: int(p.get("order") or 999))

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)
    shutil.copytree(ROOT / "assets", out_dir / "assets")
    if include_drafts and (CONTENT / "drafts").exists():
        for f in (CONTENT / "drafts").glob("*.pdf"):
            shutil.copy(f, out_dir / "assets" / "pdf" / f.name)
        for f in (CONTENT / "drafts").glob("*.jpg"):
            shutil.copy(f, out_dir / "assets" / "img" / f.name)
    keep = {p.get("pdf") for p in live if p.get("pdf")}
    for f in (out_dir / "assets" / "pdf").glob("*"):
        if f.name not in keep:
            f.unlink()

    # Home
    about = render_markdown((CONTENT / "pages" / "home.md").read_text(encoding="utf-8"))
    home = banner("", "home", SITE_NAME) + f'<div class="page prose home">{about}</div>'
    write(out_dir, "index.html", page("", SITE_NAME, home, sections, "home"))

    # Blogs index: alternating icon tiles, label bars, gold rules
    rows = ""
    for i, s in enumerate(sections):
        flip = " flip" if i % 2 else ""
        note = f'<p class="note">{html.escape(s["note"])}</p>' if s["note"] else ""
        rows += f"""<a class="section-row{flip}" href="../{s['url'].lstrip('/')}">
  <img class="tile" src="../assets/img/icon-{s['key']}.svg" alt="">
  <div class="section-text">
    <p class="label">{s['name']} Blogs</p>
    <p class="blurb">{html.escape(s['blurb'])}</p>{note}
  </div>
</a>"""
    blogs = banner("../", "blogs", "Blogs") + f'<div class="page sections">{rows}</div>'
    write(out_dir, "blogs/index.html", page("../", "Blogs", blogs, sections, "blogs"))

    # Section listings
    for s in sections:
        depth = s["url"].strip("/").count("/") + 1
        rel = "../" * depth
        items = [p for p in live if p["section"] == s["key"]]
        listing = "".join(post_row(rel, p) for p in items) or \
            '<p class="empty">The first posts in this section are on the way.</p>'
        body = banner(rel, s["key"], s["name"]) + f'<div class="page listing">{listing}</div>'
        write(out_dir, s["url"].strip("/") + "/index.html", page(rel, s["name"], body, sections, s["key"]))

    # Posts
    for p in live:
        rel = "../../"
        sec = next((s for s in sections if s["key"] == p["section"]), None)
        pdf = ""
        if p.get("pdf"):
            pdf = f'<p class="download"><a href="{rel}assets/pdf/{p["pdf"]}" download>Download PDF</a></p>'
        draft = '<p class="draft-banner">Draft preview: not published yet</p>' if p["status"] == "draft" else ""
        crumb = f'<p class="crumb"><a href="{rel}{sec["url"].lstrip("/")}">&larr; {sec["name"]}</a></p>' if sec else ""
        body = banner(rel, p["section"], sec["name"] if sec else "", tall=False) + f"""<article class="essay">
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
          banner("/", "home", "Page not found") + '<div class="page prose"><p><a href="/">Back to the home page</a></p></div>',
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
