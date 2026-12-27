"""Build the Korean exhibition and its deployment-specific search metadata."""
import argparse
import json
import shutil
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--url", help="Public Pages base URL, including the repository path")
parser.add_argument("--out", type=Path, default=ROOT)
args = parser.parse_args()
public_url = args.url
if public_url is None and (ROOT / "CNAME").is_file():
    domain = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    if domain:
        public_url = f"https://{domain}"
base = public_url.rstrip("/") + "/" if public_url else ""
if base and (urlsplit(base).scheme not in ("http", "https") or not urlsplit(base).netloc
             or urlsplit(base).query or urlsplit(base).fragment):
    parser.error("--url requires an absolute site URL without query or fragment")
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
if out != ROOT:
    shutil.copytree(ROOT / "assets", out / "assets", dirs_exist_ok=True)
    for verification_file in ROOT.glob("google*.html"):
        shutil.copyfile(verification_file, out / verification_file.name)
layout = (ROOT / "templates/layout.html").read_text(encoding="utf-8")
exhibits = json.loads((ROOT / "content/exhibits.json").read_text(encoding="utf-8"))
information = json.loads((ROOT / "content/information.json").read_text(encoding="utf-8"))
info_layout = (ROOT / "templates/information.html").read_text(encoding="utf-8")
pages = exhibits + information
paths = [""] + [item["slug"] + "/" for item in pages]


def info_links(prefix, current=None):
    links = []
    for item in information:
        active = ' aria-current="page"' if item["slug"] == current else ""
        links.append(f'<a href="{prefix}/{item["slug"]}/"{active}>{escape(item["name"])}</a>')
    return "\n".join(links)


def page_metadata(path):
    if not base:
        return ""
    address = escape(base + path, quote=True)
    return f'<link rel="canonical" href="{address}"><meta property="og:url" content="{address}">'


for item in pages:
    slug = item["slug"]
    body = (ROOT / "templates" / f"{slug}.html").read_text(encoding="utf-8")
    if item in information:
        body = info_layout.format(heading=escape(item["heading"]), navigation=info_links("..", slug),
                                  body=body)
    else:
        body = body.replace("<!-- info-links -->", info_links(".."))
    html = layout.format(title=escape(item["title"]), description=escape(item["description"]),
                         metadata=page_metadata(slug + "/"), body=body)
    target = out / slug / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")

home = (ROOT / "templates/home.html").read_text(encoding="utf-8")
search_terms = (ROOT / "content/search-terms.txt").read_text(encoding="utf-8").split()
home = home.replace("{{search_terms}}", escape(", ".join(dict.fromkeys(search_terms)), quote=True))
links = []
for item in exhibits:
    label = item.get("link_label", item["name"] + " 전시관")
    links.append(f'<a href="./{item["slug"]}/">{escape(label)}</a>')
home_metadata = page_metadata("")
if base:
    website = {"@context": "https://schema.org", "@type": "WebSite",
               "name": "링크벳", "alternateName": "LinkBET", "url": base}
    website_json = json.dumps(website, ensure_ascii=False).replace("<", "\\u003c")
    home_metadata += f'\n  <script type="application/ld+json">{website_json}</script>'
home = home.replace("<!-- pages-metadata -->", home_metadata)
home = home.replace("<!-- info-links -->", info_links("."))
home = home.replace("<!-- exhibit-links -->", "\n        ".join(links))
(out / "index.html").write_text(home, encoding="utf-8")
(out / ".nojekyll").touch()
robots = "User-agent: *\nAllow: /\n"
if base:
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in paths:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = base + path
    ET.ElementTree(sitemap).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    robots += f"\nSitemap: {base}sitemap.xml\n"
else:
    (out / "sitemap.xml").unlink(missing_ok=True)
(out / "robots.txt").write_text(robots, encoding="utf-8")
