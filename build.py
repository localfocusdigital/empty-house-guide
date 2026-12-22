"""Builds the site into dist/. Standard library only. Run: python build.py"""
import hashlib, html, json, re, shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus, urlparse

ROOT = Path(__file__).parent
CFG = json.loads((ROOT / "config.json").read_text())
BASE_URL = ("https://" + CFG["custom_domain"]) if CFG["custom_domain"] else CFG["base_url"].rstrip("/")
BASE = urlparse(BASE_URL).path.rstrip("/")
TAG, ADS = CFG["amazon_associates_tag"], CFG["adsense_publisher_id"]
CFG["monetized"] = bool(TAG or ADS)
DIST = ROOT / "dist"
esc = html.escape
# Changes whenever a static file does, so browsers never pair new pages with old styles.
VER = hashlib.sha256(b"".join(f.read_bytes() for f in sorted((ROOT / "static").rglob("*")) if f.is_file())).hexdigest()[:8]

NAV = [("freeze-check", "Freeze check"), ("checklist", "Checklist"), ("heat-or-drain", "Heat or drain"), ("guides", "All guides")]


def load(path):
    head, body = path.read_text().split("\n---\n", 1)
    page = {"slug": path.stem, "sources": [], "body": body}
    for line in head.strip().splitlines():
        key, val = line.split(": ", 1)
        if key == "source":
            page["sources"].append([s.strip() for s in val.split(" | ")])
        else:
            page[key] = val
    return page


def url(slug):
    return f"{BASE}/" if slug == "index" else f"{BASE}/{slug}/"


def expand(text, pages):
    def link(m):
        slug, label = m[1], m[2]
        assert slug in pages, f"broken link {slug}"
        return f'<a href="{url(slug)}">{label}</a>'

    def shop(m):
        if not TAG:
            return m[2]
        return (f'<a href="https://www.amazon.com/s?k={quote_plus(m[1])}&amp;tag={quote_plus(TAG)}" '
                f'rel="sponsored nofollow noopener" target="_blank">{m[2]} (paid link)</a>')

    text = re.sub(r"\{\{u:([\w-]+)\|(.+?)\}\}", link, text)
    text = re.sub(r"\{\{shop:(.+?)\|(.+?)\}\}", shop, text)
    text = re.sub(r"\{\{if:(\w+)\}\}(.*?)\{\{end\}\}", lambda m: m[2] if CFG.get(m[1]) else "", text, flags=re.S)
    text = re.sub(r"\{\{unless:(\w+)\}\}(.*?)\{\{end\}\}", lambda m: "" if CFG.get(m[1]) else m[2], text, flags=re.S)
    text = re.sub(r"\{\{cfg:(\w+)\}\}", lambda m: esc(CFG[m[1]]), text)
    return text.replace("{{freeze}}", (ROOT / "static/freeze-widget.html").read_text())


def guide_list(pages):
    items = sorted((p for p in pages.values() if "order" in p), key=lambda p: int(p["order"]))
    return '<ul class="guides">' + "".join(
        f'<li><img src="{BASE}/static/art/spot-{p["slug"]}.webp" alt="" width="900" height="600" loading="lazy"><a href="{url(p["slug"])}">{esc(p["title"])}</a><p>{esc(p["description"])}</p></li>' for p in items) + "</ul>"


def render(p, pages):
    slug = p["slug"]
    body = expand(p["body"], pages).replace("{{guides}}", guide_list(pages))
    canon = BASE_URL + url(slug)[len(BASE):]
    full = p["title"] if slug == "index" else f'{p["title"]} | {CFG["site_name"]}'
    head = [f"<title>{esc(full)}</title>", f'<meta name="description" content="{esc(p["description"])}">',
            f'<link rel="canonical" href="{canon}">', f'<meta property="og:title" content="{esc(p["title"])}">',
            f'<meta property="og:description" content="{esc(p["description"])}">', f'<meta property="og:url" content="{canon}">',
            '<meta property="og:type" content="website">', f'<meta property="og:image" content="{BASE_URL}/static/art/share.jpg">', '<meta name="twitter:card" content="summary_large_image">']
    if slug == "404":
        head.append('<meta name="robots" content="noindex">')
    if CFG["google_site_verification"]:
        head.append(f'<meta name="google-site-verification" content="{esc(CFG["google_site_verification"])}">')
    if ADS:
        head.append(f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-{esc(ADS)}" crossorigin="anonymous"></script>')
    article = "order" in p
    if article:
        head.append('<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["description"],
            "dateModified": p["updated"], "mainEntityOfPage": canon,
            "publisher": {"@type": "Organization", "name": CFG["site_name"], "url": BASE_URL + "/"}}) + "</script>")
    nav = "".join(f'<a href="{url(s)}"{" aria-current=page" if s == slug else ""}>{t}</a>' for s, t in NAV)
    top = "" if slug == "index" else f'<h1>{esc(p["title"])}</h1>'
    if article:
        top += f'<p class="stamp">Reviewed {date.fromisoformat(p["updated"]).strftime("%B %-d, %Y")}</p>'
        if TAG and "{{shop:" in p["body"]:
            top += '<p class="disclosure">Some links here are paid. As an Amazon Associate this site earns from qualifying purchases.</p>'
    if article:
        top = f'<div class="top"><div>{top}</div><img src="{BASE}/static/art/spot-{slug}.webp" alt="{esc(p["art"])}" width="900" height="600"></div>'
    src = ""
    if p["sources"]:
        src = '<section class="sources"><h2>Sources</h2><ul>' + "".join(
            f'<li><a href="{esc(u)}" rel="noopener">{esc(t)}</a></li>' for t, u in p["sources"]) + "</ul></section>"
    scripts = "".join(f'<script src="{BASE}/static/{s}?v={VER}" defer></script>' for s in p.get("scripts", "").split())
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{chr(10).join(head)}
<link rel="icon" href="{BASE}/static/icon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{BASE}/static/style.css?v={VER}">
</head>
<body data-base="{BASE}">
<a class="skip" href="#main">Skip to content</a>
<header><a class="brand" href="{url('index')}"><img src="{BASE}/static/icon.svg" alt="" width="32" height="32">{esc(CFG["site_name"])}</a><nav aria-label="Main">{nav}</nav></header>
<main id="main" class="{p.get('layout', 'text')}">
{top}
{body}
{src}
</main>
<footer><p>General information for homeowners. Your policy, local code and a licensed plumber take priority over anything here.</p>
<p><a href="{url('about')}">About and corrections</a> <a href="{url('privacy')}">Privacy</a></p></footer>
{scripts}
</body>
</html>
"""


def main():
    pages = {p.stem: load(p) for p in sorted((ROOT / "content").glob("*.html"))}
    shutil.rmtree(DIST, ignore_errors=True)
    shutil.copytree(ROOT / "static", DIST / "static", ignore=shutil.ignore_patterns("freeze-widget.html"))
    css = DIST / "static/style.css"
    css.write_text(css.read_text().replace("{{BASE}}", BASE).replace("{{VER}}", VER))
    for slug, p in pages.items():
        out = DIST / ("index.html" if slug == "index" else "404.html" if slug == "404" else f"{slug}/index.html")
        out.parent.mkdir(parents=True, exist_ok=True)
        page = render(p, pages)
        assert "{{" not in page, f"unexpanded tag in {slug}"
        out.write_text(page)
    urls = "".join(f"<url><loc>{BASE_URL + url(s)[len(BASE):]}</loc>" + (f"<lastmod>{p['updated']}</lastmod>" if "updated" in p else "") + "</url>"
                   for s, p in pages.items() if s != "404")
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n")
    (DIST / ".nojekyll").touch()
    if ADS:
        (DIST / "ads.txt").write_text(f"google.com, {ADS}, DIRECT, f08c47fec0942fa0\n")
    if CFG["custom_domain"]:
        (DIST / "CNAME").write_text(CFG["custom_domain"] + "\n")
    print(f"built {len(pages)} pages for {BASE_URL}")


main()
