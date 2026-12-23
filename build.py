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
from html import escape
from pathlib import Path
import re
import shutil
import hashlib
import sys

ROOT = Path(__file__).parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))
sys.dont_write_bytecode = True
import locations as branches

# The site's public address. Change this when the site moves to its own domain.
BASE_URL = "https://prmdigital.github.io/healthcare-pharmacy/"
LAYOUT = (SRC / "partials" / "layout.html").read_text(encoding="utf-8")
HEADER = (SRC / "partials" / "header.html").read_text(encoding="utf-8")
FOOTER = (SRC / "partials" / "footer.html").read_text(encoding="utf-8")

def version(path: str) -> str:
    """Short content hash, so browsers fetch the file again whenever it changes."""
    return hashlib.md5((ROOT / path).read_bytes()).hexdigest()[:8]


QUICK_MENU = (SRC / "partials" / "quick-menu.html").read_text(encoding="utf-8")

SERVICE_PAGES = {"new-rx", "refill", "transfer", "minor-ailments", "renewal", "blister", "compounding", "review",
                 "bp", "quit", "disposal", "delivery", "equipment", "monitoring"}
CLINIC_PAGES = {"family", "chronic", "diagnostic", "screening", "holter", "walkin", "wcb", "exams", "wound", "iud",
                "surgery", "joint", "botox"}
VACCINE_PAGES = {"free-vax", "private-vax", "travel"}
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
    listed = []
    pages = sorted((SRC / "pages").glob("*.html"))
    for page in pages:
        meta, body = parse(page.read_text(encoding="utf-8"))
        active = meta.get("active", "")
        loc = next((l for l in branches.LOCATIONS if l["page"] == page.name), None)
        hidden = page.name == "404.html" or bool(loc and branches.pending(loc))
        if hidden and loc:
            print(f"  note: {page.name} is missing its address, phone or hours (src/locations.json)")
        header = branches.fill_shared(HEADER, loc)
        if active:
            header = header.replace(f'data-key="{active}"', 'aria-current="page"')
        if active in SERVICE_PAGES:
            # Keep the parent "Services" menu item highlighted on its sub-pages
            header = header.replace('data-key="services"', 'class="is-parent-active"')
        if active in CLINIC_PAGES:
            header = header.replace('data-key="clinic"', 'class="is-parent-active"')
        if active in VACCINE_PAGES:
            header = header.replace('data-key="vaccinations"', 'class="is-parent-active"')
        if loc:
            header = header.replace('data-key="contact"', 'class="is-parent-active"', 1)
        header = re.sub(r'\s?data-key="[^"]*"', "", header)
        html = (LAYOUT
                .replace("{{title}}", escape(meta.get("title", "Healthcare Pharmacy")))
                .replace("{{base}}", BASE_URL)
                .replace("{{description}}", escape(meta.get("description", "")))
                .replace("{{canonical}}", BASE_URL + ("" if page.name == "index.html" else page.name))
                .replace("{{robots}}", '<meta name="robots" content="noindex">' if hidden else "")
                .replace("{{schema}}", branches.schema(BASE_URL, page.name, meta.get("title", ""), loc))
                .replace("{{css_v}}", version("css/styles.css"))
                .replace("{{panels_v}}", version("css/panels.css"))
                .replace("{{quick_menu}}", QUICK_MENU)
                .replace("{{js_v}}", version("js/main.js"))
                .replace("{{header}}", header)
                .replace("{{footer}}", branches.fill_shared(FOOTER, loc))
                .replace("{{body}}", branches.fill_body(body.strip(), loc)))
        (ROOT / page.name).write_text(html, encoding="utf-8")
        print(f"built {page.name}")
        if not hidden:
            listed.append(BASE_URL + ("" if page.name == "index.html" else page.name))

    urls = "\n".join(f"  <url><loc>{u}</loc></url>" for u in listed)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding="utf-8")
    make_dist([p.name for p in pages] + ["sitemap.xml"])


def make_dist(page_names):
    """Copy only the files a web host needs into dist/, ready to upload."""
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    # Empty the folder but keep it, so an open preview server doesn't block the build
    for old in dist.iterdir():
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    for name in page_names:
        shutil.copy2(ROOT / name, dist / name)
    for folder in ("css", "js", "assets"):
        shutil.copytree(ROOT / folder, dist / folder)
    (dist / ".nojekyll").touch()
    print(f"dist/ ready ({len(page_names)} files)")


if __name__ == "__main__":
    main()
