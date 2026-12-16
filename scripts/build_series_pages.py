#!/usr/bin/env python3
"""Render source-backed model-series landing pages."""
import json


def build_series_pages(root, site, base, page, esc):
    path = root / "data" / "series_pages.json"
    if not path.exists():
        return []
    records = json.loads(path.read_text(encoding="utf-8"))
    urls = []
    for item in records:
        slug = item["slug"].strip("/")
        canonical = base + "/" + slug + "/"
        series = item.get("series_name", "модельная серия")
        cover_key, excerpt_key = item.get("cover_key"), item.get("excerpt_key")
        cover = ""
        if cover_key and (site / "assets" / "covers" / (cover_key + ".webp")).exists():
            cover = (
                '<figure class="cover"><img src="/oshibkikotla/assets/covers/' + esc(cover_key) +
                '.webp" alt="' + esc(item.get("cover_alt", "Обложка руководства " + series)) +
                '" loading="lazy"><figcaption>' + esc(item.get("cover_caption", "Обложка руководства производителя для серии " + series + ".")) +
                '</figcaption></figure>'
            )
        excerpt = ""
        if excerpt_key and (site / "assets" / "excerpts" / (excerpt_key + ".webp")).exists():
            excerpt = (
                '<figure class="excerpt"><img src="/oshibkikotla/assets/excerpts/' + esc(excerpt_key) +
                '.webp" alt="' + esc(item.get("excerpt_alt", "Фрагмент официального руководства " + series)) +
                '" loading="lazy"><figcaption>' + esc(item.get("excerpt_caption", "Фрагмент оригинального руководства " + series + ".")) +
                '</figcaption></figure>'
            )
        models = ", ".join(item.get("models", []))
        groups = []
        for group in item.get("groups", []):
            rows = "".join(
                '<tr><th scope="row">' + esc(c["code"]) + '</th><td>' + esc(c["meaning"]) +
                '</td><td>' + esc(c.get("note", "")) + '</td></tr>'
                for c in group.get("codes", [])
            )
            groups.append(
                '<h2>' + esc(group["title"]) +
                '</h2><table><thead><tr><th>Код</th><th>Значение по руководству</th><th>Примечание и действия</th></tr></thead><tbody>' +
                rows + '</tbody></table>'
            )
        differences = ""
        if item.get("differences"):
            rows = "".join(
                '<tr><th scope="row">' + esc(d["code"]) + '</th><td>' + esc(d["this_series"]) +
                '</td><td>' + esc(d["other_series"]) + '</td></tr>'
                for d in item["differences"]
            )
            differences = (
                '<h2>Почему нельзя переносить коды между сериями BAXI</h2><p>' +
                esc(item.get("difference_intro", "Значения кодов зависят от серии котла.")) +
                '</p><table><thead><tr><th>Код</th><th>' + esc(series) +
                '</th><th>Другая серия</th></tr></thead><tbody>' + rows + '</tbody></table>'
            )
        quotation = ""
        if item.get("quotation"):
            q = item["quotation"]
            quotation = (
                '<div class="quotebox"><div class="qhead">Дословно из руководства</div><blockquote class="qtext">' +
                esc(q.get("text", "")) + '</blockquote><div class="qsrc">' +
                esc(q.get("page", item.get("source_name", "Руководство производителя"))) +
                '</div></div>'
            )
        faq = ""
        if item.get("faq"):
            faq = '<h2>Частые вопросы</h2>' + "".join(
                '<h3>' + esc(x["q"]) + '</h3><p>' + esc(x["a"]) + '</p>'
                for x in item["faq"]
            )
        related = "".join(
            '<p><a href="' + esc(x["url"]) + '">' + esc(x["label"]) + '</a></p>'
            for x in item.get("related_links", [])
        )
        brand_slug = item.get("brand_slug", "baxi")
        brand_label = item.get("brand_label", "BAXI")
        brand_href = "/oshibkikotla/" + brand_slug + "/"
        body = (
            '<p class="muted"><a href="/oshibkikotla/">Главная</a> / <a href="' + esc(brand_href) + '">' + esc(brand_label) + '</a> / ' + esc(series) + '</p>' +
            '<h1>' + esc(item["title"]) + '</h1><p class="lead">' + esc(item["intro"]) + '</p>' + cover + excerpt +
            '<div class="notice"><strong>Границы применимости.</strong> ' +
            esc(item.get("scope_text", "Материал относится только к моделям: " + models + ". Для другой серии расшифровки могут отличаться.")) +
            '</div><h2>Как читать индикацию</h2><p>' +
            esc(item.get("reading_text", "Сверяйте код с руководством конкретной модели.")) + '</p>' +
            "".join(groups) + differences + quotation +
            '<h2>Сброс и действия пользователя</h2><p>' +
            esc(item.get("reset_text", "Не повторяйте сброс многократно; при повторной неисправности обратитесь в сервис.")) +
            '</p><p>' + esc(item.get("user_guidance", "Запишите точный код и модель котла, затем сверьте их с руководством производителя.")) +
            '</p><p>' + esc(item.get("safety_text", "Не разбирайте котёл самостоятельно. При запахе газа вызовите аварийную газовую службу.")) +
            '</p><h2>Модели, охватываемые руководством</h2><p>' + esc(models) + '</p>' +
            '<h2>Официальный источник</h2><p><a href="' + esc(item["source_url"]) +
            '" rel="nofollow noopener">' + esc(item["source_name"]) + '</a>. ' +
            esc("Коды приведены по " + item.get("manual_section", "разделу руководства") + ", " + item.get("manual_pages", "указанным страницам") + ".") +
            '</p>' + faq + related +
            '<p><a href="' + esc(brand_href) + '">Все материалы по котлам ' + esc(brand_label) + '</a></p>'
        )
        out = site / slug
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(page(item["title"], item["description"], body, canonical), encoding="utf-8")
        urls.append(canonical)
    return urls
