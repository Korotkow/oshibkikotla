#!/usr/bin/env python3
"""Audit the generated static site before publication or SEO review."""
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from build_site import EXCERPT_DEFS

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BASE = "https://korotkow.github.io/oshibkikotla"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.in_title = False
        self.h1 = 0
        self.meta_description = False
        self.noindex = False
        self.canonical = []
        self.jsonld = 0
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        elif tag == "h1":
            self.h1 += 1
        elif tag == "meta" and attrs.get("name", "").lower() == "description":
            self.meta_description = bool(attrs.get("content", "").strip())
        elif tag == "meta" and attrs.get("name", "").lower() == "robots":
            self.noindex = "noindex" in (attrs.get("content", "").lower())
        elif tag == "link" and attrs.get("rel", "").lower() == "canonical":
            self.canonical.append(attrs.get("href", ""))
        elif tag == "script" and attrs.get("type") == "application/ld+json":
            self.jsonld += 1
        elif tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data.strip()


def main():
    if not SITE.exists():
        raise SystemExit("ERROR: каталог site/ не найден. Сначала выполните build_site.py")

    html_files = sorted(SITE.rglob("*.html"))
    errors = []
    warnings = []
    pages = []
    for path in html_files:
        rel = path.relative_to(SITE).as_posix()
        source = path.read_text(encoding="utf-8")
        parser = PageParser()
        parser.feed(source)
        if not parser.title:
            errors.append(f"{rel}: отсутствует title")
        # Redirect stubs (meta noindex) intentionally carry no H1/description/canonical.
        if not parser.noindex:
            if not parser.meta_description:
                errors.append(f"{rel}: отсутствует meta description")
            if parser.h1 != 1:
                errors.append(f"{rel}: ожидался один H1, найдено {parser.h1}")
            if len(parser.canonical) != 1 or not parser.canonical[0]:
                errors.append(f"{rel}: canonical отсутствует или указан несколько раз")
            if parser.jsonld == 0:
                warnings.append(f"{rel}: нет JSON-LD")
            if len(source) < 500:
                warnings.append(f"{rel}: подозрительно маленький HTML ({len(source)} байт)")
        pages.append({
            "path": rel,
            "title": parser.title,
            "canonical": parser.canonical[0] if parser.canonical else "",
            "redirect": parser.noindex,
        })

    sitemap = SITE / "sitemap.xml"
    if not sitemap.exists():
        errors.append("sitemap.xml отсутствует")
    else:
        text = sitemap.read_text(encoding="utf-8")
        locs = re.findall(r"<loc>(.*?)</loc>", text)
        if not locs:
            errors.append("sitemap.xml не содержит URL")
        if len(locs) != len(set(locs)):
            errors.append("sitemap.xml содержит дубли URL")
        for loc in locs:
            if not loc.startswith(BASE + "/"):
                errors.append(f"sitemap: URL вне адреса сайта: {loc}")
        for page in pages:
            if not page["redirect"] and page["canonical"] not in locs:
                warnings.append(f'{page["path"]}: canonical отсутствует в sitemap')

    robots = SITE / "robots.txt"
    if not robots.exists():
        warnings.append("robots.txt не сгенерирован")
    else:
        robots_text = robots.read_text(encoding="utf-8")
        if "Sitemap:" not in robots_text:
            warnings.append("robots.txt не содержит ссылку на sitemap")

    # Verify generated official-manual excerpt assets before publication.
    excerpt_dir = SITE / "assets" / "excerpts"
    try:
        from PIL import Image
        for slug in EXCERPT_DEFS:
            image_path = excerpt_dir / (slug + ".webp")
            if not image_path.exists():
                errors.append(f"assets/excerpts/{slug}.webp: отсутствует вырезка руководства")
                continue
            try:
                with Image.open(image_path) as image:
                    width, height = image.size
                    if width < 400 or height < 130:
                        errors.append(
                            f"assets/excerpts/{slug}.webp: слишком маленькая вырезка {width}x{height}"
                        )
                    image.verify()
            except Exception as image_error:
                errors.append(f"assets/excerpts/{slug}.webp: изображение повреждено ({image_error})")
    except ImportError:
        errors.append("Pillow недоступен: невозможно проверить изображения фрагментов руководств")

    # Check local links that point into the project site.
    missing = set()
    for path in html_files:
        parser = PageParser()
        parser.feed(path.read_text(encoding="utf-8"))
        for href in parser.links:
            parsed = urlparse(href)
            if parsed.scheme or href.startswith(("#", "mailto:", "tel:")):
                continue
            target = href.split("#", 1)[0].split("?", 1)[0]
            if target.startswith("/oshibkikotla/"):
                target = target[len("/oshibkikotla/"):]
            elif target.startswith("/"):
                continue
            if not target:
                target = "index.html"
            candidate = SITE / target.lstrip("/")
            if candidate.is_dir():
                candidate = candidate / "index.html"
            if not candidate.exists():
                missing.add(f"{path.relative_to(SITE).as_posix()} -> {href}")
    errors.extend("битая внутренняя ссылка: " + item for item in sorted(missing))

    report = {
        "pages": len(html_files),
        "errors": errors,
        "warnings": warnings,
        "result": "passed" if not errors else "failed",
    }
    (ROOT / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
