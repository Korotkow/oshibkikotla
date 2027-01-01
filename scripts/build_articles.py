"""Build editorial articles that have passed source review."""
import json
from pathlib import Path


def build_articles(root, site, base, page, esc):
    data_path = root / "data" / "articles.json"
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        data = {"articles": []}

    published = [a for a in data.get("articles", []) if a.get("status") == "published" and a.get("slug")]
    urls = []
    cards = []

    for article in published:
        slug = article["slug"].strip("/")
        canonical = f"{base}/articles/{slug}/"
        sections_html = []
        for section in article.get("sections", []):
            parts = [f'<h2>{esc(section.get("heading", ""))}</h2>']
            parts.extend(f'<p>{esc(p)}</p>' for p in section.get("paragraphs", []))
            bullets = section.get("bullets", [])
            if bullets:
                parts.append("<ul>" + "".join(f"<li>{esc(item)}</li>" for item in bullets) + "</ul>")
            sections_html.append("".join(parts))

        faq = article.get("faq", [])
        faq_html = ""
        if faq:
            faq_html = '<h2>Частые вопросы</h2>' + "".join(
                f'<h3>{esc(item.get("q", ""))}</h3><p>{esc(item.get("a", ""))}</p>'
                for item in faq
            )

        source = (
            f'<h2>Официальный источник</h2><p><a href="{esc(article.get("source_url", ""))}" '
            f'rel="nofollow noopener">{esc(article.get("source_name", "Руководство производителя"))}</a>'
            f' — {esc(article.get("source_pages", ""))}.</p>'
        )
        body = (
            f'<p class="muted"><a href="/oshibkikotla/">Главная</a> / '
            f'<a href="/oshibkikotla/baxi/">BAXI</a> / Статьи</p>'
            f'<h1>{esc(article.get("title", ""))}</h1>'
            f'<p class="lead">{esc(article.get("intro", ""))}</p>'
            f'<div class="notice"><strong>Область применимости.</strong> {esc(article.get("scope", ""))}</div>'
            + "".join(sections_html)
            + faq_html
            + source
            + f'<p class="muted">Материал проверен по официальному руководству: {esc(article.get("verified_at", ""))}.</p>'
            + '<p><a href="/oshibkikotla/baxi/">Все материалы по котлам BAXI</a></p>'
        )
        folder = site / "articles" / slug
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(
            page(article["title"], article["description"], body, canonical),
            encoding="utf-8",
        )
        urls.append(canonical)
        cards.append(
            f'<li><a href="/oshibkikotla/articles/{esc(slug)}/"><strong>{esc(article["title"])}</strong></a>'
            f'<br><span class="muted">{esc(article.get("card_description", article.get("description", "")))}</span></li>'
        )

    if cards:
        section = '<section><h2>Полезные статьи</h2><ul>' + "".join(cards) + "</ul></section>"
        for relative in ("index.html", "baxi/index.html"):
            target = site / relative
            if target.exists():
                current = target.read_text(encoding="utf-8")
                current = current.replace("</main>", section + "</main>")
                target.write_text(current, encoding="utf-8")

    return urls
