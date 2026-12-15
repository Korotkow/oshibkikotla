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
        cover_key, excerpt_key = item.get("cover_key"), item.get("excerpt_key")
        cover = ""
        if cover_key and (site / "assets" / "covers" / (cover_key + ".webp")).exists():
            cover = ('<figure class="cover"><img src="/oshibkikotla/assets/covers/' + esc(cover_key) +
                     '.webp" alt="Обложка официального руководства BAXI ECO Nova" loading="lazy">' +
                     '<figcaption>Обложка руководства производителя для серии ECO Nova.</figcaption></figure>')
        excerpt = ""
        if excerpt_key and (site / "assets" / "excerpts" / (excerpt_key + ".webp")).exists():
            excerpt = ('<figure class="excerpt"><img src="/oshibkikotla/assets/excerpts/' + esc(excerpt_key) +
                       '.webp" alt="Фрагмент страницы 26 официального руководства BAXI ECO Nova" loading="lazy">' +
                       '<figcaption>Фрагмент оригинального руководства BAXI ECO Nova, печатная страница 26.</figcaption></figure>')
        models = ", ".join(item.get("models", []))
        groups = []
        for group in item.get("groups", []):
            rows = "".join('<tr><th scope="row">' + esc(c["code"]) + '</th><td>' + esc(c["meaning"]) +
                           '</td><td>' + esc(c.get("note", "")) + '</td></tr>' for c in group.get("codes", []))
            groups.append('<h2>' + esc(group["title"]) +
                          '</h2><table><thead><tr><th>Код</th><th>Значение по руководству</th><th>Примечание</th></tr></thead><tbody>' +
                          rows + '</tbody></table>')
        body = (
            '<p class="muted"><a href="/oshibkikotla/">Главная</a> / <a href="/oshibkikotla/baxi/">BAXI</a> / ECO Nova</p>'
            '<h1>' + esc(item["title"]) + '</h1><p class="lead">' + esc(item["intro"]) + '</p>' + cover + excerpt +
            '<div class="notice"><strong>Границы применимости.</strong> Материал основан на руководстве BAXI ECO Nova (редакция до июня 2025 года) и относится к моделям: ' +
            esc(models) + '. Для другой серии BAXI расшифровки могут отличаться.</div>'
            '<h2>Как читать индикацию</h2><p>Коды отображаются с заглавной буквой E или F и номером. Раздел 19 отдельно выделяет аварийные коды, требующие ручного сброса, и предупредительные коды, блокирующие запрос на розжиг до устранения причины и не требующие обязательного ручного сброса.</p>' +
            "".join(groups) +
            '<h2>Что делать пользователю</h2><p>Запишите точный код, полное обозначение модели и момент появления неисправности. Сверьте индикацию с руководством именно вашей модификации. Не снимайте кожух и не проверяйте газовый клапан, электроды, вентилятор, прессостат, плату или дымоход самостоятельно. Не повторяйте сброс многократно: сначала должна быть установлена и устранена причина блокировки.</p>' +
            '<p>При запахе газа не включайте и не выключайте электроприборы, проветрите помещение и вызовите аварийную газовую службу. При запахе продуктов сгорания отключите котёл, проветрите помещение и обратитесь в авторизованный сервис.</p>' +
            '<h2>Модели, охватываемые руководством</h2><p>' + esc(models) + '.</p>' +
            '<h2>Официальный источник</h2><p><a href="' + esc(item["source_url"]) + '" rel="nofollow noopener">' + esc(item["source_name"]) +
            '</a>. Коды приведены по разделу 19, печатные страницы 26–30; системы безопасности — по разделу 20, страница 31.</p>' +
            '<h2>Частые вопросы</h2><h3>Можно ли применять таблицу к ECO-4s или LUNA-3?</h3><p>Нет. Эта страница относится к ECO Nova. Для ECO-4s, LUNA-3, MAIN 5 и других серий нужна отдельная таблица из соответствующего руководства.</p>' +
            '<h3>Нужно ли сбрасывать каждый код?</h3><p>Нет. Руководство отдельно указывает, что предупредительные сигналы снимаются после устранения причины. Не выполняйте сброс, если причина блокировки не установлена.</p>' +
            '<h3>Что делать, если код не исчезает?</h3><p>Прекратите попытки самостоятельного перезапуска и обратитесь в авторизованную сервисную организацию BAXI.</p>' +
            '<p><a href="/oshibkikotla/baxi/">Все проверенные материалы по котлам BAXI</a></p>'
        )
        out = site / slug
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(page(item["title"], item["description"], body, canonical), encoding="utf-8")
        urls.append(canonical)
    return urls
