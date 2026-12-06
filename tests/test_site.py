import tempfile
import unittest
from datetime import date
from pathlib import Path
import xml.etree.ElementTree as ET

from build import BuildError, build_site, load_posts, parse_post

ROOT = Path(__file__).resolve().parents[1]
ATOM = "{http://www.w3.org/2005/Atom}"


class NotesSiteTests(unittest.TestCase):
    def test_seed_content_builds_separate_indexes_articles_and_feeds(self):
        posts = load_posts(ROOT / "content")
        self.assertEqual({post.kind for post in posts}, {"blog", "til"})
        with tempfile.TemporaryDirectory() as temp:
            output = Path(temp) / "site"
            build_site(ROOT / "content", output, "https://example.test/notes/")
            for path in ("index.html", "blog/index.html", "til/index.html", "blog/small-projects-small-promise.html", "til/native-html-popover.html", "blog.xml", "til.xml"):
                self.assertTrue((output / path).is_file(), path)
            blog_feed = ET.parse(output / "blog.xml").getroot()
            self.assertEqual(blog_feed.find(f"{ATOM}entry/{ATOM}title").text, "Small projects need a small promise")
            self.assertIn("https://example.test/notes/blog/small-projects-small-promise.html", [node.text for node in blog_feed.findall(f"{ATOM}entry/{ATOM}id")])

    def test_entries_are_sorted_newest_first(self):
        posts = load_posts(ROOT / "content")
        self.assertEqual(posts, sorted(posts, key=lambda post: (post.published, post.slug), reverse=True))

    def test_rejects_missing_title_and_bad_date(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "entry.md"
            path.write_text('+++\ndate = "2026-12-06"\ndescription = "An entry"\n+++\n\nBody.\n', encoding="utf-8")
            with self.assertRaisesRegex(BuildError, "title is required"):
                parse_post(path, "blog")
            path.write_text('+++\ntitle = "Entry"\ndate = "yesterday"\ndescription = "An entry"\n+++\n\nBody.\n', encoding="utf-8")
            with self.assertRaisesRegex(BuildError, "YYYY-MM-DD"):
                parse_post(path, "blog")

    def test_rejects_empty_body_and_malformed_frontmatter(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "entry.md"
            path.write_text('+++\ntitle = "Entry"\ndate = "2026-12-06"\ndescription = "An entry"\n+++\n', encoding="utf-8")
            with self.assertRaisesRegex(BuildError, "body is required"):
                parse_post(path, "til")
            path.write_text("No metadata\n", encoding="utf-8")
            with self.assertRaisesRegex(BuildError, "start TOML metadata"):
                parse_post(path, "til")

    def test_escape_metadata_in_generated_html(self):
        with tempfile.TemporaryDirectory() as temp:
            content = Path(temp) / "content"
            (content / "blog").mkdir(parents=True)
            (content / "til").mkdir()
            (content / "blog" / "safe-title.md").write_text('+++\ntitle = "A & B"\ndate = "2026-12-06"\ndescription = "Short & useful"\n+++\n\nBody.\n', encoding="utf-8")
            output = Path(temp) / "site"
            build_site(content, output)
            html = (output / "blog" / "safe-title.html").read_text(encoding="utf-8")
            self.assertIn("A &amp; B", html)
            self.assertIn("Short &amp; useful", html)

if __name__ == "__main__":
    unittest.main()

