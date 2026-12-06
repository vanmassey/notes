"""Build a tiny static home for long-form posts and short TIL notes."""
from __future__ import annotations

import html
import os
import re
import shutil
import tomllib
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import urljoin
import xml.etree.ElementTree as ET

import markdown

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUTPUT = ROOT / "dist"
DEFAULT_SITE_URL = "https://vanmassey.github.io/notes/"
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ATOM = "http://www.w3.org/2005/Atom"
ET.register_namespace("", ATOM)


class BuildError(ValueError):
    """Raised when a writing entry has invalid metadata or content."""


@dataclass(frozen=True)
class Post:
    kind: str
    slug: str
    title: str
    published: date
    description: str
    body_html: str

    @property
    def path(self) -> str:
        return f"{self.kind}/{self.slug}.html"


def parse_post(path: Path, kind: str) -> Post:
    raw = path.read_text(encoding="utf-8-sig")
    if not raw.startswith("+++\n"):
        raise BuildError(f"{path.name}: start TOML metadata with +++")
    marker = raw.find("\n+++\n", 4)
    if marker < 0:
        raise BuildError(f"{path.name}: close TOML metadata with +++")
    try:
        metadata = tomllib.loads(raw[4:marker])
    except tomllib.TOMLDecodeError as error:
        raise BuildError(f"{path.name}: invalid TOML metadata: {error}") from error
    body = raw[marker + 5 :].strip()
    slug = path.stem
    if not SLUG_RE.fullmatch(slug):
        raise BuildError(f"{path.name}: use a lowercase hyphenated filename")
    for field in ("title", "date", "description"):
        if not isinstance(metadata.get(field), str) or not metadata[field].strip():
            raise BuildError(f"{path.name}: {field} is required")
    if not body:
        raise BuildError(f"{path.name}: post body is required")
    try:
        published = date.fromisoformat(metadata["date"])
    except ValueError as error:
        raise BuildError(f"{path.name}: date must use YYYY-MM-DD") from error
    body_html = markdown.markdown(body, extensions=["fenced_code", "tables"])
    return Post(kind, slug, metadata["title"].strip(), published, metadata["description"].strip(), body_html)


def load_posts(content_dir: Path = CONTENT) -> list[Post]:
    posts = []
    seen = set()
    for kind in ("blog", "til"):
        folder = content_dir / kind
        for path in sorted(folder.glob("*.md")):
            post = parse_post(path, kind)
            key = (kind, post.slug)
            if key in seen:
                raise BuildError(f"duplicate entry: {kind}/{post.slug}")
            seen.add(key)
            posts.append(post)
    return sorted(posts, key=lambda post: (post.published, post.slug), reverse=True)


def layout(title: str, body: str, stylesheet: str = "style.css", description: str = "") -> str:
    description_tag = f'<meta name="description" content="{html.escape(description, quote=True)}">' if description else ""
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  {description_tag}
  <title>{html.escape(title)} · Max van Massey</title>
  <link rel="stylesheet" href="{stylesheet}">
</head>
<body>
  <header><a class="wordmark" href="index.html">MAX VAN MASSEY</a><nav><a href="blog/index.html">Blog</a><a href="til/index.html">TIL</a></nav></header>
  <main>{body}</main>
  <footer>Short notes and longer stories by Max van Massey. <a href="https://github.com/vanmassey">GitHub</a></footer>
</body>
</html>
'''


def listing(posts: list[Post], heading: str, description: str, stylesheet: str) -> str:
    cards = []
    for post in posts:
        cards.append(
            f'<article class="entry"><p class="date">{post.published.isoformat()}</p>'
            f'<h2><a href="{html.escape(post.slug)}.html">{html.escape(post.title)}</a></h2>'
            f'<p>{html.escape(post.description)}</p></article>'
        )
    empty = '<p class="empty">New writing will appear here.</p>' if not cards else ""
    return layout(heading, f'<p class="eyebrow">{heading}</p><h1>{heading}</h1><p class="lede">{html.escape(description)}</p>{empty}{"".join(cards)}', stylesheet, description)


def article_page(post: Post) -> str:
    back = "../blog/index.html" if post.kind == "blog" else "../til/index.html"
    kind_label = "Longer note" if post.kind == "blog" else "Today I learned"
    body = (
        f'<p class="eyebrow"><a href="{back}">{kind_label}</a> · {post.published.isoformat()}</p>'
        f'<article><h1>{html.escape(post.title)}</h1><p class="lede">{html.escape(post.description)}</p>{post.body_html}</article>'
    )
    return layout(post.title, body, "../style.css", post.description)


def write_feed(posts: list[Post], kind: str, output: Path, site_url: str) -> None:
    title = "Max van Massey — Blog" if kind == "blog" else "Max van Massey — TIL"
    feed = ET.Element(f"{{{ATOM}}}feed")
    ET.SubElement(feed, f"{{{ATOM}}}title").text = title
    ET.SubElement(feed, f"{{{ATOM}}}id").text = urljoin(site_url, f"{kind}.xml")
    updated = posts[0].published if posts else date.today()
    ET.SubElement(feed, f"{{{ATOM}}}updated").text = f"{updated.isoformat()}T00:00:00Z"
    ET.SubElement(feed, f"{{{ATOM}}}link", {"href": urljoin(site_url, f"{kind}.xml"), "rel": "self"})
    for post in posts:
        entry = ET.SubElement(feed, f"{{{ATOM}}}entry")
        ET.SubElement(entry, f"{{{ATOM}}}title").text = post.title
        ET.SubElement(entry, f"{{{ATOM}}}id").text = urljoin(site_url, post.path)
        ET.SubElement(entry, f"{{{ATOM}}}link", {"href": urljoin(site_url, post.path)})
        ET.SubElement(entry, f"{{{ATOM}}}updated").text = f"{post.published.isoformat()}T00:00:00Z"
        ET.SubElement(entry, f"{{{ATOM}}}summary").text = post.description
    ET.ElementTree(feed).write(output, encoding="utf-8", xml_declaration=True)


def build_site(content_dir: Path = CONTENT, output_dir: Path = OUTPUT, site_url: str = DEFAULT_SITE_URL) -> list[Post]:
    posts = load_posts(content_dir)
    site_url = site_url.rstrip("/") + "/"
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    (output_dir / "style.css").write_text((ROOT / "style.css").read_text(encoding="utf-8"), encoding="utf-8")
    blog = [post for post in posts if post.kind == "blog"]
    tils = [post for post in posts if post.kind == "til"]
    home_rows = []
    for kind, heading, items in (("blog", "Blog", blog), ("til", "TIL", tils)):
        entries = "".join(
            f'<li><time datetime="{post.published.isoformat()}">{post.published.isoformat()}</time> <a href="{post.path}">{html.escape(post.title)}</a></li>'
            for post in items[:4]
        ) or "<li>New writing will appear here.</li>"
        home_rows.append(f'<section><h2><a href="{kind}/index.html">{heading}</a></h2><ul>{entries}</ul><a class="feed" href="{kind}.xml">Atom feed</a></section>')
    home = '<p class="eyebrow">Notes, experiments and things learned</p><h1>A small writing home.</h1><p class="lede">Longer project stories in the blog; short, useful discoveries in TIL.</p><div class="streams">' + "".join(home_rows) + "</div>"
    (output_dir / "index.html").write_text(layout("Home", home, "style.css", "Short notes and longer project stories."), encoding="utf-8")
    for kind, items in (("blog", blog), ("til", tils)):
        folder = output_dir / kind
        folder.mkdir()
        description = "Longer stories about projects and ideas." if kind == "blog" else "Small, practical things learned while building."
        (folder / "index.html").write_text(listing(items, "Blog" if kind == "blog" else "Today I learned", description, "../style.css"), encoding="utf-8")
        for post in items:
            (folder / f"{post.slug}.html").write_text(article_page(post), encoding="utf-8")
        write_feed(items, kind, output_dir / f"{kind}.xml", site_url)
    return posts


if __name__ == "__main__":
    site_url = os.environ.get("SITE_URL", DEFAULT_SITE_URL)
    built = build_site(site_url=site_url)
    print(f"Built {len(built)} entries into {OUTPUT}")
