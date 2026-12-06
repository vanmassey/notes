# Notes

A small writing home with two streams: longer project stories on the blog and short, practical discoveries in TIL. Each stream has its own index and Atom feed.

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
.venv/Scripts/activate  # Windows
# On macOS or Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory dist
```

Open <http://localhost:8000>.

## Add a note

Add a Markdown file under `content/blog/` or `content/til/` with TOML metadata:

```toml
+++
title = "A useful small discovery"
date = "2026-12-06"
description = "One sentence that helps someone decide to read."
+++

Write the note in Markdown.
```

Run `python build.py` to create the site and the separate `blog.xml` and `til.xml` Atom feeds.

## Limits

This is a static site: publishing happens when the GitHub Pages workflow builds the repository. It has no comments, accounts, analytics, or server-side features. The TIL feed is for short practical discoveries; the blog feed is for longer stories.

## Tests

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Future work

- Add tags only when a useful set of notes has accumulated
