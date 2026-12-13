#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.58.0", "tomlkit==0.14.0"]
# ///
"""Generate a social sharing screenshot from a locally rendered Zola page."""

import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import tomllib
from html.parser import HTMLParser
from urllib.parse import urlsplit
from urllib.request import urlopen
import xml.etree.ElementTree as ET

import tomlkit
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:1111"
DEFAULT_PAGE = "pages/about.md"
DEFAULT_IMAGE = ROOT / "static" / "og-default.png"
PORTFOLIO_PAGE = "pages/portfolio.md"
PORTFOLIO_IMAGE = ROOT / "static" / "og" / "portfolio.png"
VERSION = "1.58.0"
DOCKERFILE = f"""FROM mcr.microsoft.com/playwright:v{VERSION}-noble
RUN npm install --prefix /opt/og --no-audit --no-fund playwright@{VERSION}
CMD ["/opt/og/node_modules/.bin/playwright", "run-server", "--host", "0.0.0.0", "--port", "3000"]
"""
IMAGE = "zola-og-playwright:" + hashlib.sha256(DOCKERFILE.encode()).hexdigest()[:12]


class Error(Exception):
    pass


class PageInfo(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.source = None
        self.title = ""
        self.in_title = False
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article":
            self.source = attrs.get("data-source-path")
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def fetch(url):
    with urlopen(url, timeout=5) as response:
        # Reject a local site's redirect to an external website.
        if urlsplit(response.url).netloc != urlsplit(BASE).netloc:
            raise Error(f"Unexpected redirect outside the local site: {response.url}")
        return response.read().decode("utf-8")


def article_input(value):
    path = Path(value)
    if path.is_absolute() or path.parts not in [(path.name,), ("content", path.name)]:
        raise Error("Pass a filename or content/<filename>, directly inside content/.")
    article = ROOT / "content" / path.name
    if article.suffix != ".md" or article.name in ("index.md", "_index.md"):
        raise Error("Input must be an article Markdown file, not a section index.")
    if not article.is_file() or article.resolve().parent != ROOT / "content":
        raise Error(f"Article not found inside content/: {path.name}")
    raw = article.read_bytes()
    text = raw.decode("utf-8")
    match = re.match(r"\A\+\+\+\r?\n(.*?)^\+\+\+[^\S\r\n]*(?:\r?\n|$)", text, re.S | re.M)
    if not match:
        raise Error("Article must have +++ delimited TOML front matter.")
    metadata = tomlkit.parse(match[1])
    if not isinstance(metadata.get("title"), str):
        raise Error("Article has no title.")
    if metadata.get("render", True) is False or metadata.get("redirect_to"):
        raise Error("The article must render a page, rather than redirect or disable rendering.")
    return article, raw, text, match, metadata


def run(command, **kwargs):
    return subprocess.run(command, check=True, timeout=kwargs.pop("timeout", 600), **kwargs)


def ensure_image():
    if not shutil.which("docker"):
        raise Error("Docker is required. Install Docker Desktop and start its daemon.")
    result = subprocess.run(["docker", "info"], capture_output=True, text=True, timeout=20)
    if result.returncode:
        raise Error("Docker is unavailable. Start its daemon.\n" + result.stderr.strip())
    exists = subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True, timeout=20)
    if exists.returncode:
        print("Building the cached Playwright image (first run may take several minutes)...", flush=True)
        run(["docker", "build", "-t", IMAGE, "-"], input=DOCKERFILE, text=True, timeout=1800)


def ensure_site(stack, draft):
    with socket.socket() as probe:
        occupied = probe.connect_ex(("127.0.0.1", 1111)) == 0
    if occupied:
        print(f"Checking the existing site at {BASE}...", flush=True)
    else:
        if not shutil.which("zola"):
            raise Error("Zola is required to start the local site.")
        temporary = stack.enter_context(tempfile.TemporaryDirectory(prefix="zola-og-site-"))
        output = str(Path(temporary) / "public")
        log = stack.enter_context(tempfile.TemporaryFile(mode="w+"))
        command = ["zola", "serve", "--interface", "127.0.0.1", "--port", "1111", "-o", output]
        if draft:
            command.append("--drafts")
        process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=log)

        def stop():
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

        stack.callback(stop)
        print(f"Starting Zola at {BASE} with temporary output...", flush=True)
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            if process.poll() is not None:
                log.seek(0)
                raise Error("Zola failed to start:\n" + log.read())
            try:
                fetch(BASE)
                break
            except (OSError, TimeoutError):
                time.sleep(0.25)
        else:
            log.seek(0)
            raise Error("Timed out waiting for Zola:\n" + log.read())
    config = tomllib.loads((ROOT / "zola.toml").read_text())
    if PageInfo(fetch(BASE)).title.strip() != config["title"]:
        raise Error("Port 1111 is occupied by a different site; stop it and retry.")


def find_page(source_path):
    # Let Zola resolve slug/path/slugification rather than reimplementing its rules.
    sitemap = ET.fromstring(fetch(BASE + "/sitemap.xml"))
    for element in sitemap.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc"):
        parts = urlsplit(element.text)
        url = BASE + parts.path + ("?" + parts.query if parts.query else "")
        if PageInfo(fetch(url)).source == source_path:
            return url
    raise Error(
        f"Cannot find {source_path} in the running site's sitemap. Ensure this project's "
        "current templates are running and the article is rendered and included in the sitemap. "
        "For a draft, restart the existing server with --drafts."
    )


def browser_server(stack):
    name = f"zola-og-{os.getpid()}-{os.urandom(4).hex()}"

    def stop():
        subprocess.run(["docker", "rm", "-f", name], capture_output=True, timeout=30)

    stack.callback(stop)
    run(["docker", "run", "-d", "--rm", "--init", "--shm-size=1g", "--name", name,
         "-p", "127.0.0.1::3000", IMAGE], stdout=subprocess.DEVNULL)
    port = run(["docker", "port", name, "3000/tcp"], capture_output=True, text=True).stdout.strip().rsplit(":", 1)[1]
    deadline = time.monotonic() + 60
    while time.monotonic() < deadline:
        logs = subprocess.run(["docker", "logs", name], capture_output=True, text=True, timeout=10)
        if "Listening on" in logs.stdout + logs.stderr:
            return f"ws://127.0.0.1:{port}/"
        time.sleep(0.25)
    raise Error("Timed out starting Playwright:\n" + logs.stdout + logs.stderr)


def portfolio_card(page):
    hero = page.locator("main .hero")
    hero.locator("h1").wait_for()
    # Frame the live headline and portrait for a thumbnail-sized reading surface.
    page.add_style_tag(content="""
        .site-header, .hero .intro, .hero .profile-links { display: none; }
        main.wrap { width: 100%; }
        .hero { height: 630px; padding: 60px 72px; column-gap: 44px; }
        .hero h1 { font-size: 92px; line-height: .98; margin-block: 20px; }
        .hero h1::after {
            content: "Turning Complexity into Reliable Systems";
            display: block;
            margin-top: 28px;
            color: var(--muted);
            font: 400 28px/1.35 Inter, sans-serif;
            letter-spacing: normal;
        }
        .hero .role { font-size: 16px; }
        .hero .portrait { width: 336px; }
        .hero .portrait figcaption { font-size: 12px; }
    """)
    hero.locator(".portrait img").evaluate("img => img.decode()")
    page.evaluate("document.fonts.ready")
    return hero.screenshot(type="png", animations="disabled")


def screenshot(endpoint, url, source_path):
    with sync_playwright() as playwright:
        browser = playwright.chromium.connect(endpoint, expose_network="<loopback>", timeout=30000)
        try:
            scheme = "dark" if source_path == PORTFOLIO_PAGE else "light"
            context = browser.new_context(viewport={"width": 1200, "height": 900},
                                          device_scale_factor=1, color_scheme=scheme, reduced_motion="reduce")
            page = context.new_page()
            response = page.goto(url, wait_until="load", timeout=45000)
            if response is None or response.status != 200:
                raise Error(f"Page did not return HTTP 200: {url}")
            if source_path == PORTFOLIO_PAGE:
                return portfolio_card(page)
            article = page.locator("article.p-article")
            if article.get_attribute("data-source-path") != source_path:
                raise Error(f"The rendered page does not match {source_path}.")
            try:
                page.evaluate("""async () => {
                    const required = [
                        '300 34px "Source Sans Pro"',
                        '400 18px "Atkinson Hyperlegible"',
                        '700 18px "Atkinson Hyperlegible"',
                        'italic 400 18px "Atkinson Hyperlegible"',
                        'italic 700 18px "Atkinson Hyperlegible"',
                    ];
                    for (const font of required) {
                        const faces = await document.fonts.load(font);
                        if (!faces.length || faces.some(face => face.status !== 'loaded')) {
                            throw new Error(`Required font unavailable: ${font}`);
                        }
                    }
                    await document.fonts.ready;
                }""")
            except Exception as error:
                raise Error(f"Could not load required site fonts: {error}") from error
            title = article.locator("header h1").first
            box = title.bounding_box()
            if box is None:
                raise Error("Page title is not visible.")
            y = max(0, box["y"] - 24)
            # Allow a full-height crop even for very short articles. No page colors change.
            page.evaluate("height => document.body.style.minHeight = `${height}px`", y + 630)
            page.evaluate("""bottom => {
                const images = [...document.images].filter(img => img.getBoundingClientRect().top < bottom);
                images.forEach(img => img.loading = 'eager');
            }""", y + 630)
            page.wait_for_function("""bottom => [...document.images]
                .filter(img => img.getBoundingClientRect().top < bottom)
                .every(img => img.complete && img.naturalWidth > 0)""", arg=y + 630, timeout=15000)
            # Recalculate after images/fonts have settled.
            y = max(0, title.bounding_box()["y"] - 24)
            return page.screenshot(type="png", full_page=True,
                                   clip={"x": 0, "y": y, "width": 1200, "height": 630},
                                   animations="disabled", timeout=30000)
        finally:
            browser.close()


def atomic_write(path, data):
    descriptor, temporary = tempfile.mkstemp(prefix=".og-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(data)
        os.chmod(temporary, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def save(article, original, text, match, metadata, png):
    relative = f"og/{article.stem}.png"
    destination = ROOT / "static" / relative
    metadata.setdefault("extra", tomlkit.table())
    metadata["extra"]["og_image"] = relative
    metadata["extra"]["og_image_alt"] = f"Preview of {metadata['title']}"
    front = tomlkit.dumps(metadata)
    # Keep the front matter's newline convention, and preserve every body byte.
    if "\r\n" in match[1]:
        front = front.replace("\r\n", "\n").replace("\n", "\r\n")
    updated = (text[:match.start(1)] + front + text[match.end(1):]).encode("utf-8")
    if article.read_bytes() != original:
        raise Error("Article changed during capture; retry to avoid overwriting those edits.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    previous = destination.read_bytes() if destination.exists() else None
    atomic_write(destination, png)
    try:
        atomic_write(article, updated)
    except BaseException:
        if previous is None:
            destination.unlink(missing_ok=True)
        else:
            atomic_write(destination, previous)
        raise
    print(f"Saved {destination.relative_to(ROOT)} (1200×630)")
    print(f"Updated {article.relative_to(ROOT)} [extra]. Commit both files to publish.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  ./generate-og.py 2026-12-07-data-structures-design-in-rust.md
  ./generate-og.py --default
  ./generate-og.py --portfolio

Requires uv, Zola, and a running Docker daemon. uv installs the pinned Python
dependencies automatically. The first run builds/downloads a cached Docker image
containing Chromium and Playwright; deleting that image is safe, as the script
recreates it. No host browser installation or permanent service is needed.

Reuses this site's server on port 1111, or temporarily starts Zola. Saves a light
1200x630 article crop under static/og/ and configures [extra] in the article.
With --default, saves the About page crop to static/og-default.png.
With --portfolio, saves the portfolio hero to static/og/portfolio.png.
Regenerate after changing the source page opening or site styling. Generated images
are intended to be committed; this script does not deploy or change branches.
""")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("article", nargs="?",
                        help="Markdown filename inside content/, optionally prefixed with content/")
    source.add_argument("--default", action="store_true", help="Regenerate the site-wide preview from About")
    source.add_argument("--portfolio", action="store_true", help="Regenerate the portfolio share card")
    args = parser.parse_args()
    from contextlib import ExitStack

    def interrupt(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, interrupt)
    try:
        if args.default or args.portfolio:
            source_path = PORTFOLIO_PAGE if args.portfolio else DEFAULT_PAGE
            draft = False
        else:
            article, original, text, match, metadata = article_input(args.article)
            source_path = article.name
            draft = metadata.get("draft", False)
        ensure_image()
        with ExitStack() as stack:
            ensure_site(stack, draft)
            url = BASE + "/portfolio/" if args.portfolio else find_page(source_path)
            print(f"Capturing {url}...", flush=True)
            png = screenshot(browser_server(stack), url, source_path)
            if args.default or args.portfolio:
                destination = PORTFOLIO_IMAGE if args.portfolio else DEFAULT_IMAGE
                atomic_write(destination, png)
                print(f"Saved {destination.relative_to(ROOT)} (1200×630)")
            else:
                save(article, original, text, match, metadata, png)
    except KeyboardInterrupt:
        print("\nInterrupted; local services started by this script were stopped.", file=sys.stderr)
        return 130
    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
