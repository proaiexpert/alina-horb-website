#!/usr/bin/env python3
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://alinahorb.com"
PUBLIC_ROBOTS = "index, follow, max-image-preview:large"
PRIVATE_ROBOTS = "noindex, follow"
VERSION = "20260717-ux1"
NAV_CSS_VERSION = "20261227-growth1"

ROUTES = [
    ("index.html", f"{BASE}/", f"{BASE}/", f"{BASE}/ru/"),
    ("ru/index.html", f"{BASE}/ru/", f"{BASE}/", f"{BASE}/ru/"),
    ("about/index.html", f"{BASE}/about/", f"{BASE}/about/", f"{BASE}/ru/about/"),
    ("ru/about/index.html", f"{BASE}/ru/about/", f"{BASE}/about/", f"{BASE}/ru/about/"),
    ("consultations/index.html", f"{BASE}/consultations/", f"{BASE}/consultations/", f"{BASE}/ru/consultations/"),
    ("ru/consultations/index.html", f"{BASE}/ru/consultations/", f"{BASE}/consultations/", f"{BASE}/ru/consultations/"),
    ("notes/index.html", f"{BASE}/notes/", f"{BASE}/notes/", f"{BASE}/ru/notes/"),
    ("ru/notes/index.html", f"{BASE}/ru/notes/", f"{BASE}/notes/", f"{BASE}/ru/notes/"),
    ("notes/first-consultation/index.html", f"{BASE}/notes/first-consultation/", f"{BASE}/notes/first-consultation/", f"{BASE}/ru/notes/first-consultation/"),
    ("ru/notes/first-consultation/index.html", f"{BASE}/ru/notes/first-consultation/", f"{BASE}/notes/first-consultation/", f"{BASE}/ru/notes/first-consultation/"),
    ("notes/how-to-start-the-conversation/index.html", f"{BASE}/notes/how-to-start-the-conversation/", f"{BASE}/notes/how-to-start-the-conversation/", f"{BASE}/ru/notes/how-to-start-the-conversation/"),
    ("ru/notes/how-to-start-the-conversation/index.html", f"{BASE}/ru/notes/how-to-start-the-conversation/", f"{BASE}/notes/how-to-start-the-conversation/", f"{BASE}/ru/notes/how-to-start-the-conversation/"),
    ("notes/when-coping-stops-helping/index.html", f"{BASE}/notes/when-coping-stops-helping/", f"{BASE}/notes/when-coping-stops-helping/", f"{BASE}/ru/notes/when-coping-stops-helping/"),
    ("ru/notes/when-coping-stops-helping/index.html", f"{BASE}/ru/notes/when-coping-stops-helping/", f"{BASE}/notes/when-coping-stops-helping/", f"{BASE}/ru/notes/when-coping-stops-helping/"),
    ("notes/stress-relocation-and-lost-support/index.html", f"{BASE}/notes/stress-relocation-and-lost-support/", f"{BASE}/notes/stress-relocation-and-lost-support/", f"{BASE}/ru/notes/stress-relocation-and-lost-support/"),
    ("ru/notes/stress-relocation-and-lost-support/index.html", f"{BASE}/ru/notes/stress-relocation-and-lost-support/", f"{BASE}/notes/stress-relocation-and-lost-support/", f"{BASE}/ru/notes/stress-relocation-and-lost-support/"),
    ("notes/constant-arguments-with-partner/index.html", f"{BASE}/notes/constant-arguments-with-partner/", f"{BASE}/notes/constant-arguments-with-partner/", f"{BASE}/ru/notes/constant-arguments-with-partner/"),
    ("ru/notes/constant-arguments-with-partner/index.html", f"{BASE}/ru/notes/constant-arguments-with-partner/", f"{BASE}/notes/constant-arguments-with-partner/", f"{BASE}/ru/notes/constant-arguments-with-partner/"),
    ("notes/fear-of-another-panic-attack/index.html", f"{BASE}/notes/fear-of-another-panic-attack/", f"{BASE}/notes/fear-of-another-panic-attack/", f"{BASE}/ru/notes/fear-of-another-panic-attack/"),
    ("ru/notes/fear-of-another-panic-attack/index.html", f"{BASE}/ru/notes/fear-of-another-panic-attack/", f"{BASE}/notes/fear-of-another-panic-attack/", f"{BASE}/ru/notes/fear-of-another-panic-attack/"),
    ("notes/choose-online-psychologist/index.html", f"{BASE}/notes/choose-online-psychologist/", f"{BASE}/notes/choose-online-psychologist/", f"{BASE}/ru/notes/choose-online-psychologist/"),
    ("ru/notes/choose-online-psychologist/index.html", f"{BASE}/ru/notes/choose-online-psychologist/", f"{BASE}/notes/choose-online-psychologist/", f"{BASE}/ru/notes/choose-online-psychologist/"),
    ("privacy/index.html", f"{BASE}/privacy/", f"{BASE}/privacy/", f"{BASE}/ru/privacy/"),
    ("ru/privacy/index.html", f"{BASE}/ru/privacy/", f"{BASE}/privacy/", f"{BASE}/ru/privacy/"),
]

ARTICLE_PATHS = {path for path, *_ in ROUTES if "notes/" in path and path not in {"notes/index.html", "ru/notes/index.html"}}
PRIVACY_PATHS = {"privacy/index.html", "ru/privacy/index.html"}
INDEXABLE_PATHS = {path for path, *_ in ROUTES} - PRIVACY_PATHS
errors = []


def require(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def count(pattern: str, text: str) -> int:
    return len(re.findall(pattern, text, flags=re.I | re.S))


for relative, canonical, ua_url, ru_url in ROUTES:
    path = ROOT / relative
    require(path.is_file(), f"Missing route file: {relative}")
    if not path.is_file():
        continue
    text = path.read_text(encoding="utf-8")
    depth = len(Path(relative).parent.parts)
    asset = "../" * depth + "assets/"

    require(count(r"<title>.*?</title>", text) == 1, f"{relative}: expected one title")
    require(count(r'<meta\s+name="description"\s+content="[^"]+"\s*/?>', text) == 1, f"{relative}: expected one meta description")
    expected_robots = PRIVATE_ROBOTS if relative in PRIVACY_PATHS else PUBLIC_ROBOTS
    require(text.count(f'<meta name="robots" content="{expected_robots}">') == 1, f"{relative}: indexing directive mismatch")
    if relative in INDEXABLE_PATHS:
        require("noindex" not in text.lower(), f"{relative}: noindex remains after launch")
    require(text.count(f'<link rel="canonical" href="{canonical}">') == 1, f"{relative}: canonical mismatch")
    if ua_url is None and ru_url is None:
        # TASK027: approved UA-only editorial preview; no phantom Russian URL.
        require('rel="alternate" hreflang=' not in text, f"{relative}: unpaired article advertises hreflang")
        require('<a href="../../ru/notes/" lang="ru" hreflang="ru">RU</a>' in text, f"{relative}: language switch must lead to existing RU Notes hub")
    else:
        require(text.count(f'<link rel="alternate" hreflang="uk" href="{ua_url}">') == 1, f"{relative}: UA hreflang mismatch")
        require(text.count(f'<link rel="alternate" hreflang="ru" href="{ru_url}">') == 1, f"{relative}: RU hreflang mismatch")
    require(count(r"<h1\b", text) == 1, f"{relative}: expected one H1")

    ids = re.findall(r'\bid="([^"]+)"', text)
    duplicates = sorted({value for value in ids if ids.count(value) > 1})
    require(not duplicates, f"{relative}: duplicate IDs {duplicates}")
    require("financialstreamllc@gmail.com" not in text and "alinahorb1991@gmail.com" not in text, f"{relative}: legacy Gmail found")

    require(f'{asset}css/site.global-chrome.v1.css?v={VERSION}' in text, f"{relative}: direct global chrome CSS missing")
    require(f'{asset}css/site.navigation.v1.css?v={NAV_CSS_VERSION}' in text, f"{relative}: direct navigation CSS missing")
    require(f'{asset}js/site.navigation.v1.js?v={VERSION}' in text, f"{relative}: direct navigation JS missing")
    require("site.global-chrome.v1.js" not in text, f"{relative}: runtime chrome renderer remains")
    require("site.chrome.v3.js" not in text, f"{relative}: utility mutation runtime remains")
    require("site.notes-images.v3-1.js" not in text, f"{relative}: image mutation runtime remains")
    require('data-site-footer="canonical"' in text, f"{relative}: canonical footer marker missing")
    require("favicon-ag.svg" in text, f"{relative}: SVG favicon missing")
    require("&display=optional" in text and "&display=swap" not in text, f"{relative}: stable font-display policy missing")

    if relative in ARTICLE_PATHS:
        require('"@type": "Article"' in text, f"{relative}: Article schema missing")
        require('"@type": "BreadcrumbList"' in text, f"{relative}: BreadcrumbList schema missing")
        require('"@type": "Person"' in text, f"{relative}: Person author schema missing")
        require('<meta property="og:type" content="article">' in text, f"{relative}: article OG type missing")
        require(f'<meta property="og:url" content="{canonical}">' in text, f"{relative}: OG URL mismatch")
        require(count(r'<meta\s+property="og:image"\s+content="https://alinahorb\.com/[^"]+"\s*/?>', text) == 1, f"{relative}: OG image missing")
        require(count(r'<meta\s+property="og:image:width"\s+content="\d+"\s*/?>', text) == 1, f"{relative}: OG image width missing")
        require(count(r'<meta\s+property="og:image:height"\s+content="\d+"\s*/?>', text) == 1, f"{relative}: OG image height missing")
        expected_og_mime = ("image/png" if "fear-of-another-panic-attack/" in relative else ("image/jpeg" if "constant-arguments-with-partner/" in relative or "choose-online-psychologist/" in relative else "image/webp"))
        require(f'<meta property="og:image:type" content="{expected_og_mime}">' in text, f"{relative}: OG image MIME mismatch")
        if "choose-online-psychologist/" in relative:
            require('class="contents article-toc"' in text and 'class="notes-choice-main"' in text, f"{relative}: dedicated Note 07 in-page navigation missing")
        else:
            require('has-editorial-rail' in text and 'editorial-rail-placeholder' in text, f"{relative}: stable article rail geometry missing")

error_page = ROOT / "404.html"
require(error_page.is_file(), "404.html missing")
if error_page.is_file():
    error_text = error_page.read_text(encoding="utf-8")
    require(count(r"<title>.*?</title>", error_text) == 1, "404.html: expected one title")
    require(error_text.count('<meta name="robots" content="noindex, follow">') == 1, "404.html: noindex, follow missing")
    require('<link rel="canonical"' not in error_text, "404.html: canonical must be absent")
    require(count(r"<h1\b", error_text) == 1, "404.html: expected one H1")
    require('data-custom-404="alinahorb"' in error_text, "404.html: custom-page marker missing")
    for href in ('href="/"', 'href="/ru/"', 'href="/consultations/"', 'href="/ru/consultations/"', 'href="/notes/"', 'href="/ru/notes/"'):
        require(href in error_text, f"404.html: recovery link missing: {href}")
    require("favicon-ag.svg" in error_text, "404.html: favicon missing")
    require("assets/css/site.404.v1.css" in error_text, "404.html: dedicated stylesheet missing")

for home in (ROOT / "index.html", ROOT / "ru/index.html"):
    if home.is_file():
        text = home.read_text(encoding="utf-8")
        relative = home.relative_to(ROOT).as_posix()
        for css_name in (
            "site.v3-1.css", "site.v3-1-stability.css", "site.global-chrome.v1.css",
            "site.navigation.v1.css", "site.privacy.v3-2.css", "site.intake.v3-2.css",
            "site.notes-hub.v3-2.css", "site.notes-images.v3.css",
        ):
            require(css_name in text, f"{relative}: explicit stylesheet missing: {css_name}")
        require("site.footer.v3-2.css" not in text, f"{relative}: legacy footer stylesheet remains")
        require('"@type": "Person"' in text, f"{relative}: Person schema missing")
        if relative == "index.html":
            require('"@type": "WebSite"' in text, "index.html: root WebSite schema missing")
            require('"name": "Аліна Горб"' in text, "index.html: preferred site name missing")
            require('"Алина Горб"' in text and '"alinahorb.com"' in text, "index.html: site-name alternates missing")
        else:
            require('"@type": "WebSite"' not in text, "ru/index.html: competing subdirectory WebSite schema remains")

for css_relative in ("assets/css/site.v2.css", "assets/css/site.v3-1.css"):
    css = (ROOT / css_relative).read_text(encoding="utf-8")
    require(":focus-visible" in css and "outline:" in css, f"{css_relative}: visible focus rule missing")
    require(".skip-link:focus" in css and "translateY(0)" in css, f"{css_relative}: skip-link focus reveal missing")

config = (ROOT / "assets/js/site-config.v2.js").read_text(encoding="utf-8")
require("appendStylesheet" not in config and 'createElement("link")' not in config, "site-config: runtime CSS/favicon injection remains")
require('formEndpoint: "https://formspree.io/f/mvzezana"' in config, "site-config: approved Formspree endpoint missing")
require('formMode: "formspree"' in config, "site-config: production form mode missing")
require('turnstileSiteKey: "0x4AAAAAAD2wlldaSXK8Bp9f"' in config, "site-config: approved Turnstile site key missing")
require('email: "hello@alinahorb.com"' in config, "site-config: public email mismatch")

sitemap_path = ROOT / "sitemap.xml"
require(sitemap_path.is_file(), "sitemap.xml missing")
if sitemap_path.is_file():
    root = ET.parse(sitemap_path).getroot()
    namespace = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [node.text for node in root.findall("sm:url/sm:loc", namespace)]
    expected = [canonical for path, canonical, _, _ in ROUTES if path in INDEXABLE_PATHS]
    require(locations == expected, f"sitemap route/order mismatch: {locations}")
    require(len(locations) == len(set(locations)) == len(expected), "sitemap duplicates or missing URLs")

robots_path = ROOT / "robots.txt"
require(robots_path.is_file(), "robots.txt missing")
if robots_path.is_file():
    robots = robots_path.read_text(encoding="utf-8")
    require("User-agent: *" in robots, "robots.txt user-agent missing")
    require("Allow: /" in robots, "robots.txt allow policy missing")
    require(f"Sitemap: {BASE}/sitemap.xml" in robots, "robots.txt sitemap directive missing")
    require("Disallow:" not in robots, "robots.txt contains a blocking directive")

workflow = (ROOT / ".github/workflows/deploy-pages.yml").read_text(encoding="utf-8")
require("python3 scripts/apply-turnstile-v3-2.py" in workflow, "Turnstile runtime builder not wired into deployment")
require("python3 scripts/apply-indexing-launch-v3-2.py" in workflow, "indexing launch step not wired")
require("python3 scripts/validate-release-readiness.py" in workflow, "deployment validator not wired")
require("cp sitemap.xml _site/" in workflow and "cp robots.txt _site/" in workflow, "deployment does not copy sitemap/robots")
require("cp 404.html _site/" in workflow, "deployment does not copy custom 404")
require("test -f _site/sitemap.xml" in workflow and "test -f _site/robots.txt" in workflow, "deployment does not assert sitemap/robots")
require("test -f _site/404.html" in workflow, "deployment does not assert custom 404")

if errors:
    print("Release readiness validation failed:")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print(f"Release readiness validation passed for {len(INDEXABLE_PATHS)} indexable routes and {len(PRIVACY_PATHS)} noindex privacy routes")
