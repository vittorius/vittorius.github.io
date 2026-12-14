"""Run with the script's uv environment, or uv run --with playwright==1.58.0
--with tomlkit==0.14.0 python -m unittest discover -s tests.
"""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import browser_capture


spec = importlib.util.spec_from_file_location("generate_og", Path(__file__).resolve().parents[1] / "generate-og.py")
og = importlib.util.module_from_spec(spec)
spec.loader.exec_module(og)


class ArticleTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        root = Path(self.directory.name).resolve()
        (root / "content").mkdir()
        self.addCleanup(patch.stopall)
        patch.object(og, "ROOT", root).start()
        self.article = root / "content" / "2026-12-07-example.md"

    def write(self, front='title = "Example"\n', newline="\n"):
        text = "+++\n" + front + "+++\n\nOpening paragraph, preserved exactly.\n"
        self.article.write_bytes(text.replace("\n", newline).encode())

    def test_preserves_body_comments_and_existing_extra(self):
        self.write('title = "Example" # keep\n\n[taxonomies]\ntags = ["rust"]\n\n[extra]\ntoc = true # keep too\nog_image = "old.png"\n')
        args = og.article_input(self.article.name)
        body = self.article.read_bytes().split(b"+++", 2)[2]
        og.save(*args, b"image")
        updated = self.article.read_bytes()
        self.assertEqual(updated.split(b"+++", 2)[2], body)
        self.assertIn(b'# keep\n', updated)
        self.assertIn(b'toc = true # keep too', updated)
        metadata = og.article_input(self.article.name)[4]
        self.assertEqual(metadata["taxonomies"]["tags"], ["rust"])
        self.assertEqual(metadata["extra"]["og_image"], "og/2026-12-07-example.png")

    def test_adds_extra_preserves_crlf_and_is_idempotent(self):
        self.write(newline="\r\n")
        og.save(*og.article_input("content/" + self.article.name), b"first")
        first = self.article.read_bytes()
        og.save(*og.article_input(self.article.name), b"second")
        self.assertEqual(first, self.article.read_bytes())
        self.assertNotIn(b"\n", first.replace(b"\r\n", b""))
        self.assertEqual((og.ROOT / "static/og/2026-12-07-example.png").read_bytes(), b"second")

    def test_rejects_paths_indexes_and_missing_inputs(self):
        for value in ("../example.md", "/tmp/example.md", "content/pages/about.md", "_index.md", "missing.md"):
            with self.subTest(value=value), self.assertRaises(og.Error):
                og.article_input(value)

    def test_rejects_redirects_and_disabled_rendering(self):
        for setting in ('redirect_to = "https://example.com"\n', 'render = false\n'):
            self.write('title = "Example"\n' + setting)
            with self.assertRaises(og.Error):
                og.article_input(self.article.name)

    def test_concurrent_edit_is_not_overwritten(self):
        self.write()
        args = og.article_input(self.article.name)
        self.article.write_bytes(b"Changed by author")
        with self.assertRaisesRegex(og.Error, "changed during capture"):
            og.save(*args, b"image")
        self.assertEqual(self.article.read_bytes(), b"Changed by author")
        self.assertFalse((og.ROOT / "static").exists())

    def test_rolls_back_image_if_metadata_write_fails(self):
        self.write()
        destination = og.ROOT / "static/og/2026-12-07-example.png"
        destination.parent.mkdir(parents=True)
        destination.write_bytes(b"old image")
        original = self.article.read_bytes()
        write = og.atomic_write

        def fail_article(path, data):
            if path == self.article:
                raise OSError("simulated failure")
            write(path, data)

        with patch.object(og, "atomic_write", side_effect=fail_article), self.assertRaises(OSError):
            og.save(*og.article_input(self.article.name), b"new image")
        self.assertEqual(destination.read_bytes(), b"old image")
        self.assertEqual(self.article.read_bytes(), original)

    def test_zola_resolves_custom_slug_or_path(self):
        for path in ("/custom-slug/", "/an/explicit/path/"):
            sitemap = f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://production.test{path}</loc></url></urlset>'
            pages = {og.BASE + "/sitemap.xml": sitemap,
                     og.BASE + path: f'<article data-source-path="{self.article.name}">'}
            with patch.object(og, "fetch", side_effect=pages.__getitem__):
                self.assertEqual(og.find_page(self.article.name), og.BASE + path)

    def test_rebuilds_deleted_docker_image(self):
        from subprocess import CompletedProcess
        with patch.object(browser_capture.shutil, "which", return_value="docker"), \
             patch.object(browser_capture.subprocess, "run", side_effect=[CompletedProcess([], 0), CompletedProcess([], 1)]), \
             patch.object(browser_capture, "run") as build:
            browser_capture.ensure_image()
        self.assertEqual(build.call_args.args[0], ["docker", "build", "-t", browser_capture.IMAGE, "-"])


if __name__ == "__main__":
    unittest.main()
