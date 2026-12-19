"""Build the static site.

Each page in src/pages/ starts with a small header block:

    <!--
    title: Page title
    description: Meta description
    active: services
    -->

The page body is wrapped with the shared header and footer from src/partials/
and written to the project root (index.html, services.html, ...).
A clean copy of just the website files is also written to dist/, ready to
upload to any web host.

Run:  python build.py
"""
from pathlib import Path
import re
import shutil
import hashlib

ROOT = Path(__file__).parent
SRC = ROOT / "src"
LAYOUT = (SRC / "partials" / "layout.html").read_text(encoding="utf-8")
HEADER = (SRC / "partials" / "header.html").read_text(encoding="utf-8")
FOOTER = (SRC / "partials" / "footer.html").read_text(encoding="utf-8")

def version(path: str) -> str:
    """Short content hash, so browsers fetch the file again whenever it changes."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


SERVICE_PAGES = {"new-rx", "refill", "transfer", "minor-ailments", "travel"}
META_RE =re.compile(r"\A\s*<!--(.*?)-->\s*", re.S)


def parse(text: str):
    m = META_RE.match(text)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def main():
    pages = sorted((SRC / "pages").glob("*.html"))
    for page in pages:
        meta, body = parse(page.read_text(encoding="utf-8"))
        active = meta.get("active", "")
        header = HEADER
        if active:
            header = header.replace(f'data-key="{active}"', 'aria-current="page"')
        if active in SERVICE_PAGES:
            # Keep the parent "Services" menu item highlighted on its sub-pages
            header = header.replace('data-key="services"', 'class="is-parent-active"')
        header = re.sub(r'\s?data-key="[^"]*"', "", header)
        html = (LAYOUT
                .replace("{{title}}", meta.get("title", "Healthcare Pharmacy"))
                .replace("{{description}}", meta.get("description", ""))
                .replace("{{page}}", page.name)
                .replace("{{css_v}}", version("css/styles.css"))
                .replace("{{js_v}}", version("js/main.js"))
                .replace("{{header}}", header)
                .replace("{{footer}}", FOOTER)
                .replace("{{body}}", body.strip()))
        (ROOT / page.name).write_text(html, encoding="utf-8")
        print(f"built {page.name}")

    make_dist([p.name for p in pages])


def make_dist(page_names):
    """Copy only the files a web host needs into dist/, ready to upload."""
    dist = ROOT / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir()
    for name in page_names:
        shutil.copy2(ROOT / name, dist / name)
    for folder in ("css", "js", "assets"):
        shutil.copytree(ROOT / folder, dist / folder)
    (dist / ".nojekyll").touch()
    print(f"dist/ ready ({len(page_names)} pages)")


if __name__ == "__main__":
    main()
