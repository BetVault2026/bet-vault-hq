"""Check local HTML references and sitemap coverage without external requests."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import json

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://www.betvaulthq.co.uk"
errors = []
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.canonical = None
        self.robots = ""
        self.h1 = 0
        self.title = False
        self.description = False
        self.in_schema = False
        self.schemas = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "h1": self.h1 += 1
        if tag == "title": self.title = True
        if tag == "meta" and a.get("name") == "description": self.description = bool(a.get("content"))
        if tag == "meta" and a.get("name") == "robots": self.robots = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": self.canonical = a.get("href")
        for key in ("href", "src"):
            if a.get(key): self.links.append(a[key])
        if tag == "script" and a.get("type") == "application/ld+json":
            self.in_schema = True
            self.schemas.append("")
    def handle_data(self, data):
        if self.in_schema: self.schemas[-1] += data
    def handle_endtag(self, tag):
        if tag == "script": self.in_schema = False

expected = set()
pages = sorted(ROOT.glob("*.html"))
for file in pages:
    p = Page()
    p.feed(file.read_text(encoding="utf-8"))
    canonical = ORIGIN + ("/" if file.stem == "index" else "/" + file.stem)
    if p.canonical != canonical: errors.append(f"{file.name}: unexpected canonical")
    if p.h1 != 1 or not p.title or not p.description: errors.append(f"{file.name}: heading or metadata")
    if "noindex" not in p.robots: expected.add(canonical)
    for schema in p.schemas:
        try: json.loads(schema)
        except ValueError: errors.append(f"{file.name}: malformed JSON-LD")
    for link in p.links:
        parts = urlsplit(link)
        if parts.scheme or parts.netloc or not parts.path: continue
        target = ROOT / unquote(parts.path.lstrip("/"))
        if not target.exists() and not target.with_suffix(".html").exists():
            errors.append(f"{file.name}: missing {link}")
namespace = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
actual = {x.text for x in ET.parse(ROOT / "sitemap.xml").findall(".//s:loc", namespace)}
if actual != expected: errors.append(f"Sitemap missing: {expected-actual}; unexpected: {actual-expected}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"PASS: {len(pages)} HTML pages; {len(actual)} sitemap URLs; local references, metadata and structured data.")
