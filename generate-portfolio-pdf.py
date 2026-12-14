#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.58.0", "pymupdf==1.26.7"]
# ///
"""Build a continuous-height portfolio PDF from the current checkout using uv, Zola and Docker."""

import argparse
from contextlib import ExitStack
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import tomllib
import unicodedata
from urllib.parse import unquote, urlsplit

import pymupdf
from playwright.sync_api import sync_playwright

from browser_capture import Error, atomic_write, browser_server, ensure_image


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "static" / "portfolio.pdf"
PAGE_STYLE = """
    :root { print-color-adjust: exact; }
    .skip, .site-header nav { display: none; }
    .site-header, .study-info { position: static; }
"""


def local_assets(route, site, base):
    """Serve the fresh build under its production URLs, including PDF link targets."""
    url = urlsplit(route.request.url)
    if url.netloc != base.netloc:
        route.abort()
        return
    prefix = base.path.rstrip("/") + "/"
    path = unquote(url.path)
    if not path.startswith(prefix):
        route.fulfill(status=404)
        return
    asset = (site / path.removeprefix(prefix)).resolve()
    if asset.is_dir():
        asset /= "index.html"
    if asset.is_relative_to(site) and asset.is_file():
        route.fulfill(path=asset)
    else:
        route.fulfill(status=404)


def navigate(page, url):
    # A distinct document URL keeps same-page navigation links pointing to the
    # public website even when their destination is in another printed segment.
    response = page.goto(url + "?portfolio-pdf", wait_until="load")
    if not response or not response.ok:
        raise Error(f"Could not load {url}")


def normalized(text):
    return "".join(unicodedata.normalize("NFKC", text).casefold().split())


def append_segment(output, page, label):
    page.add_style_tag(content=PAGE_STYLE)
    page.evaluate("""async () => {
        const images = [...document.images];
        for (const image of images) image.loading = 'eager';
        await Promise.all(images.map(image => image.decode()));
        await document.fonts.ready;
        for (const font of document.fonts) {
            if (font.status === 'error') throw Error('Font failed: ' + font.family);
        }
    }""")
    expected = page.locator(
        "h1, h2, h3, .intro p, .prose p, blockquote, figcaption a, "
        ".writing-link p, footer a"
    ).all_inner_texts()
    # Allow one CSS pixel for Chromium's rounding from layout to paper units.
    height = page.evaluate("Math.ceil(document.documentElement.getBoundingClientRect().height) + 1")
    data = page.pdf(width=f"{page.viewport_size['width']}px", height=f"{height}px",
                    print_background=True)
    with pymupdf.open(stream=data, filetype="pdf") as part:
        if len(part) != 1:
            raise Error(f"{label}: expected one continuous page, got {len(part)}.")
        content = normalized(part[0].get_text())
        for snippet in expected:
            # Headings and footer links can end in a decorative arrow painted
            # in a separate column.
            words = normalized(snippet.rstrip(" ↗"))
            if words and words not in content:
                raise Error(f"{label}: missing PDF text: {snippet[:120]}")
        output.insert_pdf(part)
        print(f"{label}: {height}px tall", flush=True)


def capture(page, home, output):
    navigate(page, home)
    projects = page.locator("#work .project-card > a").evaluate_all(
        "links => links.map(link => link.href)"
    )
    if not projects or len(set(projects)) != len(projects):
        raise Error("Expected distinct project links in the Selected work grid.")
    # Split at the first section after the card grid. Keep future sections on
    # the closing pages without maintaining a list of their IDs.
    page.locator("#work").evaluate("""work => {
        while (work.nextElementSibling) work.nextElementSibling.remove();
    }""")
    page.locator("#contact").evaluate("footer => footer.remove()")
    append_segment(output, page, "Portfolio and project cards")

    for project in projects:
        navigate(page, project)
        append_segment(output, page, page.locator(".study h1").inner_text())

    navigate(page, home)
    page.locator("#work").evaluate("""work => {
        while (work.previousElementSibling) work.previousElementSibling.remove();
        work.remove();
    }""")
    page.locator(".site-header").evaluate("header => header.remove()")
    page.locator("#recommendations details").evaluate_all(
        "sections => sections.forEach(section => section.open = true)"
    )
    append_segment(output, page, "Recommendations, writing and contact")


def generate():
    base = tomllib.loads((ROOT / "zola.toml").read_text())["base_url"].rstrip("/")
    ensure_image()
    with ExitStack() as stack:
        temporary = stack.enter_context(tempfile.TemporaryDirectory(prefix="portfolio-pdf-"))
        site = Path(temporary).resolve() / "public"
        subprocess.run(["zola", "build", "-o", str(site)], cwd=ROOT, check=True)
        endpoint = browser_server(stack)
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.connect(endpoint, timeout=30000)
        stack.callback(browser.close)
        page = browser.new_page(viewport={"width": 1320, "height": 900},
                                color_scheme="light", reduced_motion="reduce")
        page.route("**/*", lambda route: local_assets(route, site, urlsplit(base)))
        page.emulate_media(media="screen")
        with pymupdf.open() as output:
            capture(page, base + "/portfolio/", output)
            output.set_metadata({"title": "Viktor Zahorodnii — Portfolio", "author": "Viktor Zahorodnii"})
            data = output.tobytes(garbage=4, deflate=True)
        with pymupdf.open(stream=data, filetype="pdf") as result:
            if any(not sheet.get_text().strip() and not sheet.get_image_info() for sheet in result):
                raise Error("Unexpected empty sheet in the assembled PDF.")
        atomic_write(OUTPUT, data)
        print(f"Saved {OUTPUT.relative_to(ROOT)} ({len(data):,} bytes)")


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()

    def interrupt(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, interrupt)
    try:
        generate()
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as error:
        sys.exit(f"Error: {error}")
