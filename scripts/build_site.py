#!/usr/bin/env python3
"""Build a static, source-backed boiler error directory."""
import base64
import html
import json
import urllib.request
import shutil
from pathlib import Path
from build_series_pages import build_series_pages
from build_articles import build_articles

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BASE = "https://korotkow.github.io/oshibkikotla"
BRANDS = [
    ("baxi", "Baxi", "Коды ошибок газовых котлов Baxi"),
    ("vaillant", "Vaillant", "Коды ошибок котлов Vaillant"),
    ("navien", "Navien", "Коды ошибок газовых котлов Navien"),
    ("protherm", "Protherm", "Коды ошибок котлов Protherm"),
    ("ariston", "Ariston", "Коды ошибок газовых котлов Ariston"),
    ("bosch", "Bosch", "Коды ошибок газовых котлов Bosch"),
    ("buderus", "Buderus", "Коды ошибок котлов Buderus"),
    ("grand-ital", "Grand Ital", "Коды ошибок газовых котлов Grand Ital"),
    ("ferroli", "Ferroli", "Коды ошибок газовых котлов Ferroli"),
]

# Обложки руководств (assets/covers/*.webp в репо хранятся как base64-текст; при сборке декодируются)
COVERS = {
    "bosch": "Bosch Gaz 6000 W",
    "buderus": "Buderus Logamax U072",
    "navien": "Navien Deluxe Coaxial",
    "ferroli": "Ferroli DIVAtech D",
    "ariston": "Ariston CLAS EVO",
    "ariston-egis-plus": "Ariston EGIS PLUS 24 FF / CF",
    "protherm": "Protherm Panther",
    "protherm-gepard": "Protherm Gepard 23 MTV",
    "vaillant-tec": "Vaillant turboTEC / atmoTEC",
    "vaillant-ecotec": "Vaillant ecoTEC",
    "baxi-luna3": "Baxi LUNA-3",
    "baxi-main5": "Baxi MAIN 5",
    "baxi-slim2": "Baxi SLIM 2.230 i / 2.300 i / 2.300 Fi",
    "baxi-eco-nova": "BAXI ECO Nova 10F / 14F / 18F / 24F / 1.24F / 31F / 1.31F",
    "baxi-eco-four": "BAXI ECO Four 24 F / 24 / 1.24 F / 1.14 F / 1.24 / 1.14",
    "baxi-eco-4s": "BAXI ECO 4S 10 F / 18 F / 24 / 24 F / 1.24 F",
}

MANUALS = {
    "bosch": "https://baltgaz.ru/upload/iblock/731/pklc4anyzyvqa9hm12ys80m76f21nyaa/%D0%B0%D0%BA%D1%82%D1%83%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9%206000-24%D1%81.pdf",
    "buderus": "https://kermi-fko.ru/files/editors/Doc/Buderus/Logamax%20U072/6720882241-buderus.pdf",
    "navien": "https://termo-volga.ru/upload/iblock/d78/%D0%A0%D1%83%D0%BA%D0%BE%D0%B2%D0%BE%D0%B4%D1%81%D1%82%D0%B2%D0%BE%20%D0%BF%D0%BE%D0%BB%D1%8C%D0%B7%D0%BE%D0%B2%D0%B0%D1%82%D0%B5%D0%BB%D1%8F%20USER%20MANUAL_Deluxe_Coaxial(10K-30K).pdf",
    "ferroli": "https://service.ferroli.ru/files/12983",
    "grand-ital": "https://storage.by.prom.st/98709_debora_instruk__lzovatelya.pdf",
    "ariston": "https://www.c-o-k.ru/library/instructions/ariston/gazovie-nastennie-kotly/20264/67444.pdf",
    "ariston-egis-plus": "https://ezelazny.pl/media/wysiwyg/Podgrzewacze_wody/Kotly_gazowe/Ariston/instrukcja_Egis_Plus_24.pdf",
    "protherm": "https://www.c-o-k.ru/library/instructions/protherm/gazovie-nastennie-kotly/17892/62215.pdf",
    "protherm-gepard": "https://shop-protherm.ru/wa-data/public/shop/img/pdf/instr/gepard2015-user-manual-642613.pdf",
    "vaillant-tec": "https://image.stoking.ru/uploads/image/kotly-dlya-otopleniya/gazovye-kotly/vaillant/turbotec/10015249/rukovodsvto.pdf",
    "vaillant-ecotec": "https://thermomir.ru/files/it/2174_5749.pdf",
    "baxi-luna3": "https://baxi.ru/upload/iblock/5a9/b963yehgrzf8zsdezhtvmicn1za4gfcv/Luna-3-kotly_instruktsiya.pdf",
    "baxi-main5": "https://baxi.ru/upload/iblock/541/Main-5-kotly-_-instruktsiya.pdf",
    "baxi-slim2": "https://baxi.ru/upload/iblock/eef/judf1pvttafub9ne239gy8e7w31ij5n7/SLIM-2.230i_2.300i_2.300Fi-kotly-chugunnye_instruktsiya.pdf",
    "baxi-eco-nova": "https://baxi.ru/upload/iblock/529/4mcw0hrujibe5n3yrgvbfr578jvjwyk1/ECO-Nova-_do-06.2025_-kotly-_-instruktsiya.pdf",
    "baxi-eco-four": "https://baxi.ru/upload/iblock/dff/c05nyadmulj4zzk3bpi3nn9qotj3kpn5/Eco-Four-kotly-_-instruktsiya.pdf",
    "baxi-eco-4s": "https://baxi.ru/upload/iblock/890/eco-4s-kotly-_-instruktsiya.pdf",
}

# Вырезки официальных руководств: slug -> (марка, страница PDF, x0, y0, x1, y1), координаты в пунктах страницы.
EXCERPT_SEARCH = {
    # Text anchors are used where the old hand-entered coordinates pointed at a neighboring code.
    "gepard-f28": ("F.28", 150),
    "egis-plus-108": ("108", 110),
}

EXCERPT_DEFS = {
    "gaz6000-c6": ("bosch", 38, 35, 274, 560, 322),
    "gaz6000-c7": ("bosch", 38, 35, 322, 560, 346),
    "gaz6000-ce": ("bosch", 38, 35, 346, 560, 370),
    "gaz6000-e9": ("bosch", 38, 35, 419, 560, 548),
    "gaz6000-ea": ("bosch", 38, 35, 548, 560, 789),
    "gaz6000-fd": ("bosch", 39, 35, 124, 560, 140),
    "u072-2e": ("buderus", 36, 38, 547, 560, 591),
    "u072-3c": ("buderus", 36, 38, 608, 560, 652),
    "u072-4c": ("buderus", 37, 38, 66, 560, 184),
    "u072-6a": ("buderus", 37, 38, 230, 560, 488),
    "deluxe-02": ("navien", 48, 40, 345, 372, 376),
    "deluxe-03": ("navien", 48, 40, 121, 372, 146),
    "deluxe-12": ("navien", 48, 40, 172, 372, 197),
    "deluxe-13": ("navien", 48, 40, 401, 372, 422),
    "divatech-a01": ("ferroli", 21, 14, 79, 298, 332),
    "divatech-f05": ("ferroli", 23, 14, 22, 298, 316),
    "divatech-f37": ("ferroli", 24, 14, 270, 298, 351),
    "clasevo-108": ("ariston", 30, 26, 307, 400, 454),
    "panther-f20": ("protherm", 9, 35, 161, 560, 272),
    "panther-f22": ("protherm", 9, 35, 271, 560, 527),
    "turbotec-f22": ("vaillant-tec", 20, 35, 145, 415, 187),
    "turbotec-f28": ("vaillant-tec", 20, 35, 186, 415, 292),
    "turbotec-f33": ("vaillant-tec", 20, 35, 289, 415, 357),
    "atmotec-f36": ("vaillant-tec", 20, 35, 340, 415, 403),
    "ecotec-f75": ("vaillant-ecotec", 13, 295, 555, 580, 758),
    "egis-plus-108": ("ariston-egis-plus", 8, 35, 405, 560, 610),
    "gepard-f28": ("protherm-gepard", 18, 80, 180, 190, 295),
    "luna3-e01": ("baxi-luna3", 8, 35, 256.1, 560, 277.2),
    "luna3-e02": ("baxi-luna3", 8, 35, 290.4, 560, 311.5),
    "luna3-e03": ("baxi-luna3", 8, 35, 319.2, 560, 340.3),
    "luna3-e04": ("baxi-luna3", 8, 35, 337.9, 560, 358.9),
    "luna3-e05": ("baxi-luna3", 8, 35, 351.7, 560, 372.7),
    "luna3-e06": ("baxi-luna3", 8, 35, 365.5, 560, 386.6),
    "luna3-e10": ("baxi-luna3", 8, 35, 388.9, 560, 410.0),
    "luna3-e11": ("baxi-luna3", 8, 35, 417.1, 560, 438.2),
    "luna3-e25": ("baxi-luna3", 8, 35, 440.6, 560, 461.6),
    "luna3-e35": ("baxi-luna3", 8, 35, 469.5, 560, 490.5),
    "main5-e01": ("baxi-main5", 7, 35, 131.6, 560, 154.3),
    "main5-e02": ("baxi-main5", 7, 35, 145.8, 560, 168.5),
    "main5-e03": ("baxi-main5", 7, 35, 160.0, 560, 182.7),
    "main5-e04": ("baxi-main5", 7, 35, 176.4, 560, 199.0),
    "main5-e05": ("baxi-main5", 7, 35, 194.9, 560, 217.6),
    "main5-e06": ("baxi-main5", 7, 35, 211.3, 560, 233.9),
    "main5-e07": ("baxi-main5", 7, 35, 225.5, 560, 248.1),
    "main5-e08": ("baxi-main5", 7, 35, 239.7, 560, 262.3),
    "main5-e09": ("baxi-main5", 7, 35, 256.0, 560, 278.7),
    "main5-e10": ("baxi-main5", 7, 35, 278.1, 560, 300.7),
    "main5-e22": ("baxi-main5", 7, 35, 303.6, 560, 326.2),
    "main5-e25": ("baxi-main5", 7, 35, 325.6, 560, 348.3),
    "main5-e26": ("baxi-main5", 7, 35, 346.6, 560, 369.3),
    "main5-e27": ("baxi-main5", 7, 35, 367.6, 560, 390.3),
    "main5-e35": ("baxi-main5", 7, 35, 386.2, 560, 408.8),
    "slim2-ind10-ind8-datchik-tyagi": ("baxi-slim2", 9, 35, 343.7, 560, 577.9),
    "slim2-ind9-ind8-peregrev": ("baxi-slim2", 9, 35, 411.5, 560, 524.5),
    "slim2-ind8-blok-gaza": ("baxi-slim2", 9, 35, 525.1, 560, 666.4),
    "slim2-qaa73-10": ("baxi-slim2", 27, 60, 443.6, 590, 454.9),
    "slim2-qaa73-20": ("baxi-slim2", 27, 60, 454.4, 590, 465.8),
    "slim2-qaa73-50": ("baxi-slim2", 27, 60, 465.3, 590, 476.6),
    "slim2-qaa73-60": ("baxi-slim2", 27, 60, 476.1, 590, 487.5),
    "slim2-qaa73-110": ("baxi-slim2", 27, 60, 487.0, 590, 498.3),
    "slim2-qaa73-133": ("baxi-slim2", 27, 60, 497.8, 590, 509.1),
    "slim2-qaa73-151": ("baxi-slim2", 27, 60, 508.6, 590, 528.3),
    "slim2-qaa73-160": ("baxi-slim2", 27, 60, 527.8, 590, 539.2),
    "slim2-qaa73-162": ("baxi-slim2", 27, 60, 538.7, 590, 550.1),
    "slim2-qaa73-164": ("baxi-slim2", 27, 60, 549.6, 590, 563.8),
    "baxi-eco-nova-errors": ("baxi-eco-nova", 26, 42, 185, 555, 805),
    "baxi-eco-four-errors": ("baxi-eco-four", 7, 55, 430, 540, 650),
    "baxi-eco-4s-errors": ("baxi-eco-4s", 7, 50, 365, 555, 690),
    "debora-e1": ("grand-ital", 36, 30, 30, 565, 810),
    "debora-e2": ("grand-ital", 36, 30, 30, 565, 810),
    "debora24a-e3": ("grand-ital", 36, 30, 30, 565, 810),
    "debora24s-e3": ("grand-ital", 36, 30, 30, 565, 810),
    "debora-e4": ("grand-ital", 36, 30, 30, 565, 810),
    "debora-e5": ("grand-ital", 37, 30, 30, 565, 810),
    "debora-e6": ("grand-ital", 37, 30, 30, 565, 810),
    "debora-e15": ("grand-ital", 37, 30, 30, 565, 810),
    "debora-e76": ("grand-ital", 37, 30, 30, 565, 810),
    "debora-e78": ("grand-ital", 37, 30, 30, 565, 810),
    "debora-e31": ("grand-ital", 11, 30, 30, 565, 810),
    "debora-e99": ("grand-ital", 11, 30, 30, 565, 810),
}

FAVICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" rx="14" fill="#0d1117"/>'
    '<path d="M32 9C41 20 46 27 46 37a14 14 0 0 1-28 0c0-10 5-17 14-28Z" fill="#58a6ff"/>'
    '<path d="M32 26c4 6 7 10 7 15a7 7 0 0 1-14 0c0-5 3-9 7-15Z" fill="#0d1117"/>'
    '</svg>'
)

YANDEX_METRIKA = """
<!-- Yandex.Metrika counter -->
<script type="text/javascript">
    (function(m,e,t,r,i,k,a){
        m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
        m[i].l=1*new Date();
        for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
        k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
    })(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=114865521', 'ym');

    ym(114865521, 'init', {ssr:true, webvisor:true, clickmap:true, ecommerce:"dataLayer", referrer: document.referrer, url: location.href, accurateTrackBounce:true, trackLinks:true});
</script>
<noscript><div><img src="https://mc.yandex.ru/watch/114865521" style="position:absolute; left:-9999px;" alt="" /></div></noscript>
<!-- /Yandex.Metrika counter -->
"""


def esc(value):
    return html.escape(str(value or ""), quote=True)


def read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def padded_excerpt_rect(fitz_module, page, x0, y0, x1, y1, min_width=320, min_height=70, margin=6):
    """Expand tiny row crops so the selected manual text remains readable with context."""
    page_rect = page.rect
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    width = max(x1 - x0 + margin * 2, min_width)
    height = max(y1 - y0 + margin * 2, min_height)
    width = min(width, page_rect.width)
    height = min(height, page_rect.height)
    left = max(page_rect.x0, min(cx - width / 2, page_rect.x1 - width))
    top = max(page_rect.y0, min(cy - height / 2, page_rect.y1 - height))
    return fitz_module.Rect(left, top, left + width, top + height)


def ensure_build_deps():
    try:
        import pymupdf  # noqa: F401
        import PIL  # noqa: F401
        return
    except ImportError:
        pass
    try:
        import subprocess
        import sys
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pymupdf", "pillow"], check=True)
    except Exception as deps_err:
        print(f"Вырезки: не удалось установить зависимости ({deps_err})")


def page(title, description, body, canonical):
    OG_COVERS = {"baxi","vaillant","navien","protherm","ariston","bosch","buderus","grand-ital","ferroli","kody-oshibok"}
    _seg = canonical[len(BASE):].strip("/")
    _cover_file = "kody-oshibok" if (_seg == "" or _seg == "kody-oshibok" or _seg.startswith("kody-oshibok/")) else _seg.split("/")[0]
    og_meta = (
        f'<meta property="og:image" content="{BASE}/assets/covers/{_cover_file}.webp">'
        f'<meta property="og:title" content="{esc(title)}">'
        f'<meta property="og:description" content="{esc(description)}">'
        f'<meta property="og:type" content="article">'
    ) if _cover_file in OG_COVERS else ""
    verification = (
        '<meta name="yandex-verification" content="bba4b88a5064b4c5" />'
        '<meta name="google-site-verification" content="J0s8G6qbdagPqH50DdB3fyLkryVI2HG400o5mLHJbrE">'
    ) if canonical == BASE + "/" else ""
    schema = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": title,
        "description": description,
        "url": canonical,
        "inLanguage": "ru-RU",
    }, ensure_ascii=False).replace("</", "<\\/")
    return f"""
<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" type="image/svg+xml" href="/oshibkikotla/favicon.svg">
{verification}
<title>{esc(title)}</title><meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}"><meta name="robots" content="index,follow">\n{og_meta}\n<script type="application/ld+json">{schema}</script>
<link rel="stylesheet" href="/oshibkikotla/assets/style.css?v=15">
{YANDEX_METRIKA}
</head><body>
<header class="top"><a class="logo" href="/oshibkikotla/">Главная</a><span class="top-note">Справочник неисправностей</span><nav class="top-nav"><a href="/oshibkikotla/kody-oshibok/">Каталог ошибок</a></nav><a class="promo-link" data-href="https://ipkorotkov.online/" rel="nofollow noopener"><img src="/oshibkikotla/assets/promo.webp" alt="" loading="lazy"><span>Услуги программиста</span></a></header>
<main>{body}</main>
<footer>Справочник ошибок газовых котлов · Всегда сверяйте код с руководством конкретной модели</footer>
<script>document.querySelectorAll(".promo-link").forEach(function(a){{a.href=a.getAttribute("data-href");a.rel="nofollow noopener"}});</script>
</body></html>"""


def main():
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "assets").mkdir(parents=True)
    covers_src = ROOT / "assets" / "covers"
    if covers_src.exists():
        covers_dst = SITE / "assets" / "covers"
        covers_dst.mkdir(parents=True, exist_ok=True)
        for cover_file in sorted(covers_src.glob("*.webp")):
            try:
                covers_dst.joinpath(cover_file.name).write_bytes(base64.b64decode(cover_file.read_text(encoding="utf-8").strip()))
            except Exception as decode_error:
                print(f"Обложка {cover_file.name}: не декодирована ({decode_error})")
        for cover_svg in sorted(covers_src.glob("*.svg")):
            covers_dst.joinpath(cover_svg.name).write_text(cover_svg.read_text(encoding="utf-8"), encoding="utf-8")
    promo_src = ROOT / "assets" / "promo"
    if promo_src.exists():
        for promo_file in sorted(promo_src.glob("*.b64")):
            try:
                (SITE / "assets" / promo_file.stem).write_bytes(base64.b64decode(promo_file.read_text(encoding="utf-8").strip()))
            except Exception as decode_error:
                print(f"Промо {promo_file.name}: не декодирован ({decode_error})")
    excerpts_dst = SITE / "assets" / "excerpts"
    ensure_build_deps()
    try:
        import pymupdf as fitz
    except Exception:
        fitz = None
        print("Вырезки: pymupdf недоступен, пропускаем")
    if fitz is not None:
        excerpts_dst.mkdir(parents=True, exist_ok=True)
        cache_dir = Path("/tmp/manuals")
        cache_dir.mkdir(parents=True, exist_ok=True)
        pdf_files = {}
        for brand_name, manual_url in MANUALS.items():
            dest = cache_dir / (brand_name + ".pdf")
            try:
                if not dest.exists() or dest.stat().st_size < 2000:
                    req = urllib.request.Request(manual_url, headers={"User-Agent": "Mozilla/5.0"})
                    dest.write_bytes(urllib.request.urlopen(req, timeout=90).read())
            except Exception as dl_err:
                print(f"Вырезка {brand_name}: PDF не скачан ({dl_err})")
                continue
            pdf_files[brand_name] = dest
        done = 0
        for slug_key, (brand_name, page_no, ex0, ey0, ex1, ey1) in EXCERPT_DEFS.items():
            pdf_file = pdf_files.get(brand_name)
            if pdf_file is None:
                continue
            try:
                doc = fitz.open(pdf_file)
                page_obj = doc[page_no - 1]
                search_spec = EXCERPT_SEARCH.get(slug_key)
                matches = page_obj.search_for(search_spec[0]) if search_spec else []
                if matches:
                    target = matches[0]
                    clip = fitz.Rect(
                        page_obj.rect.x0 + 30,
                        max(page_obj.rect.y0, target.y0 - 12),
                        page_obj.rect.x1 - 30,
                        min(page_obj.rect.y1, target.y1 + search_spec[1]),
                    )
                else:
                    clip = padded_excerpt_rect(fitz, page_obj, ex0, ey0, ex1, ey1)
                scale = 3.0 if slug_key.startswith("slim2-qaa73-") else 2.5
                pix = page_obj.get_pixmap(matrix=fitz.Matrix(scale, scale), clip=clip, alpha=False)
                blob = None
                try:
                    from PIL import Image as _PilImage
                    import io as _PilIo
                    img = _PilImage.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
                    buf = _PilIo.BytesIO()
                    img.save(buf, "WEBP", quality=78, method=6)
                    blob = buf.getvalue()
                except ImportError:
                    blob = pix.tobytes("png")
                doc.close()
            except Exception as ex_err:
                print(f"Вырезка {slug_key}: ошибка ({ex_err})")
                continue
            excerpts_dst.joinpath(slug_key + ".webp").write_bytes(blob)
            done += 1
        print(f"Вырезки: сгенерировано {done}/{len(EXCERPT_DEFS)}")
        import struct as _struct
        covers_out = SITE / "assets" / "covers"
        for manual_key in sorted(MANUALS):
            cover_dest = covers_out / (manual_key + ".webp")
            if cover_dest.exists():
                cdata = cover_dest.read_bytes()
                try:
                    criff = _struct.unpack("<I", cdata[4:8])[0] if cdata[:4] == b"RIFF" else -1
                except Exception:
                    criff = -1
                if criff == len(cdata) - 8 and len(cdata) > 500:
                    continue
                print(f"Обложка {manual_key}: файл в репозитории повреждён, перегенерируем")
                cover_dest.unlink()
            pdf_file = pdf_files.get(manual_key)
            if pdf_file is None:
                continue
            try:
                cdoc = fitz.open(pdf_file)
                cpage = cdoc[0]
                cscale = 480.0 / cpage.rect.width
                cpix = cpage.get_pixmap(matrix=fitz.Matrix(cscale, cscale), alpha=False)
                cblob = None
                try:
                    from PIL import Image as _CoverImage
                    import io as _CoverIo
                    cimg = _CoverImage.frombytes("RGB", (cpix.width, cpix.height), cpix.samples)
                    cbuf = _CoverIo.BytesIO()
                    cimg.save(cbuf, "WEBP", quality=75, method=6)
                    cblob = cbuf.getvalue()
                except ImportError:
                    cblob = cpix.tobytes("png")
                cdoc.close()
                covers_out.mkdir(parents=True, exist_ok=True)
                cover_dest.write_bytes(cblob)
                print(f"Обложка {manual_key}: сгенерирована из руководства ({len(cblob)} байт)")
            except Exception as cover_err:
                print(f"Обложка {manual_key}: не сгенерирована ({cover_err})")
    (SITE / "kody-oshibok").mkdir()
    (SITE / "proizvoditeli").mkdir()
    (SITE / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    errors_data = read_json(ROOT / "data" / "errors.json", {"errors": []})
    for extra_name in ("errors_extra_2026-12-06a.json", "errors_extra_2026-12-06b.json", "errors_extra_2026-12-06c.json", "errors_extra_2026-12-06d.json"):
        extra = read_json(ROOT / "data" / extra_name, {"errors": []})
        existing_slugs = {e.get("slug") for e in errors_data.get("errors", [])}
        for extra_error in extra.get("errors", []):
            if extra_error.get("slug") and extra_error.get("slug") not in existing_slugs:
                errors_data.setdefault("errors", []).append(extra_error)
                existing_slugs.add(extra_error.get("slug"))
    quotes = read_json(ROOT / "data" / "quotes.json", {}).get("quotes", {})
    discovered = read_json(ROOT / "data" / "discovered.json", {"items": []})
    errors = [e for e in errors_data.get("errors", []) if e.get("verified") and e.get("slug") and e.get("source_url") and e.get("verified_at")]

    css = """
:root{color-scheme:dark;--bg:#0d1117;--panel:#161b22;--line:#30363d;--text:#e6edf3;--muted:#9da7b3;--accent:#58a6ff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 system-ui,-apple-system,Segoe UI,sans-serif}
.top{display:flex;justify-content:space-between;align-items:center;gap:20px;padding:20px max(22px,calc((100% - 1080px)/2));border-bottom:1px solid var(--line);color:var(--muted)}
.logo{font-size:20px;font-weight:750;color:var(--text);text-decoration:none}.top-nav{display:flex;gap:18px}.top-nav a{color:var(--accent);text-decoration:none;font-weight:650}.top-nav a:hover{text-decoration:underline}main{max-width:1080px;margin:0 auto;padding:52px 22px 70px}
h1{font-size:clamp(30px,5vw,46px);line-height:1.13;letter-spacing:-1px;margin:0 0 20px}h2{margin-top:38px;font-size:24px}
p{color:#c9d1d9}.lead{font-size:19px;max-width:850px;color:#c9d1d9}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px;margin:24px 0}
.card{display:block;padding:20px;background:var(--panel);border:1px solid var(--line);border-radius:12px;color:var(--text);text-decoration:none}
.card:hover{border-color:var(--accent)}.card strong{display:block;font-size:18px;margin-bottom:6px}.muted,small{color:var(--muted)}
a{color:var(--accent)}.notice{padding:18px 20px;border-left:3px solid var(--accent);background:var(--panel);border-radius:8px;margin:28px 0}
table{width:100%;border-collapse:collapse;margin:18px 0}th,td{text-align:left;vertical-align:top;padding:12px;border:1px solid var(--line)}th{background:var(--panel)}
footer{border-top:1px solid var(--line);padding:24px;text-align:center;color:var(--muted);font-size:14px}
@media(max-width:600px){main{padding-top:36px}table{font-size:14px}}

.quotebox{padding:18px 20px;border-left:4px solid var(--accent);background:var(--panel);border-radius:8px;margin:28px 0}
.qhead{font-weight:750;font-size:15px;letter-spacing:.4px;text-transform:uppercase;color:var(--accent);margin-bottom:8px}
.qtext{margin:0;color:var(--text);font-style:italic;line-height:1.6}
.qsrc{margin-top:10px;color:var(--muted);font-size:14px}
.verifybox{padding:16px 20px;border:2px solid #f0883e;background:rgba(240,136,62,.08);border-radius:10px;margin:28px 0;font-size:17px}
.cover{margin:28px 0;text-align:center}
.cover img{width:auto;height:auto;max-width:100%;max-height:420px;object-fit:contain;display:block;margin-inline:auto;border:1px solid var(--line);border-radius:8px}
.cover figcaption{color:var(--muted);font-size:14px;margin-top:8px}
.excerpt{margin:24px 0;padding:14px;background:#fff;border:1px solid var(--line);border-radius:10px}
.excerpt img{width:auto;max-width:100%;height:auto;display:block;margin-inline:auto;object-fit:contain;border:1px solid #e5e5e5;border-radius:6px}
.excerpt figcaption{color:var(--muted);font-size:14px;margin-top:10px}
.top-note{color:var(--muted)}
.promo-link{display:flex;align-items:center;gap:8px;color:var(--accent);text-decoration:none;font-weight:650;font-size:15px;white-space:nowrap;cursor:pointer}
.promo-link img{width:34px;height:34px;object-fit:cover;border-radius:6px;border:1px solid var(--line);flex:none}
.promo-link:hover span{text-decoration:underline}
@media(max-width:700px){.top{flex-wrap:wrap;align-items:center;gap:10px 14px}.promo-link{margin-left:auto;order:4}.promo-link span{font-size:14px}}
"""
    (SITE / "assets" / "style.css").write_text(css, encoding="utf-8")

    active_brands = [
        item for item in BRANDS
        if any(str(e.get("brand", "")).lower() == item[1].lower() for e in errors)
    ]
    active_brand_names = ", ".join(name for _, name, _ in active_brands)
    brand_cards = "".join(
        f'<a class="card" href="/oshibkikotla/{slug}/"><strong>{name}</strong><span class="muted">{label}</span></a>'
        for slug, name, label in active_brands
    )
    home_body = f"""
<p class="muted">Коды ошибок · причины неисправностей · диагностика</p>
<h1>Ошибки газовых котлов: справочник кодов и неисправностей</h1>
<p class="lead">Расшифровки кодов ошибок газовых котлов с привязкой к серии оборудования и официальным руководствам производителя.</p>
<div class="notice"><strong>Важно:</strong> один и тот же код у разных серий может означать разные неисправности. Уточняйте точную модель. Не разбирайте газовую арматуру, автоматику безопасности и дымоход самостоятельно.</div>
<h2>Выберите производителя</h2><div class="grid">{brand_cards}</div>
<h2>Как пользоваться справочником</h2>
<ol><li>Сверьте полное название серии и модели на шильдике котла.</li><li>Сравните код с карточкой и руководством, на которое она ссылается.</li><li>Выполняйте только действия, прямо разрешённые пользовательской инструкцией.</li><li>При запахе газа выключите котёл, не включайте электроприборы, проветрите помещение и вызовите аварийную газовую службу.</li></ol>
<p class="muted">Опубликовано проверенных карточек: {len(errors)}. Непроверенные записи не попадают в публичный каталог.</p>
<p><a href="/oshibkikotla/kody-oshibok/">Открыть каталог кодов ошибок</a></p>
"""
    (SITE / "index.html").write_text(page(
        "Ошибки газовых котлов — коды, причины и диагностика",
        f"Справочник кодов ошибок газовых котлов {active_brand_names}. Расшифровки с привязкой к моделям и руководствам.",
        home_body, BASE + "/"
    ), encoding="utf-8")

    for slug, name, label in active_brands:
        brand_errors = [e for e in errors if str(e.get("brand", "")).lower() == name.lower()]
        rows = "".join(
            f'<li><a href="/oshibkikotla/kody-oshibok/{esc(e["slug"])}.html">{esc(e["model"])} — {esc(e["code"])}</a>: {esc(e["title"])}</li>'
            for e in brand_errors
        ) or '<p class="muted">Проверенные карточки для этого производителя будут добавляться после сверки с официальной документацией.</p>'
        body = f'<p class="muted"><a href="/oshibkikotla/">Главная</a> / Производители</p><h1>{esc(label)}</h1><p class="lead">Расшифровки привязаны к серии котла. Не переносите значение кода с одной серии на другую без проверки инструкции.</p><h2>Проверенные карточки</h2><ul>{rows}</ul>'
        folder = SITE / slug
        folder.mkdir(parents=True)
        (folder / "index.html").write_text(page(label, "Проверенные расшифровки кодов ошибок " + name + " с указанием серии котла и официальных источников.", body, BASE + "/" + slug + "/"), encoding="utf-8")
        legacy = SITE / "proizvoditeli" / slug
        legacy.mkdir(parents=True, exist_ok=True)
        target = BASE + "/" + slug + "/"
        legacy_html = f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={target}"><link rel="canonical" href="{target}"><meta name="robots" content="noindex,follow"><title>Раздел {esc(name)}</title></head><body><p>Раздел переехал: <a href="{target}">{esc(name)}</a>.</p></body></html>'
        (legacy / "index.html").write_text(legacy_html, encoding="utf-8")

    error_items = "".join(
        f'<li><a href="/oshibkikotla/kody-oshibok/{esc(e["slug"])}.html">{esc(e["brand"])} {esc(e["model"])} — {esc(e["code"])}</a>: {esc(e["title"])}</li>'
        for e in errors
    ) or "<li>Каталог пополняется после проверки документации.</li>"
    catalog_body = f'<p class="muted"><a href="/oshibkikotla/">Главная</a></p><h1>Каталог кодов ошибок газовых котлов</h1><p class="lead">Карточки с указанием серии оборудования и источника проверки.</p><ul>{error_items}</ul>'
    (SITE / "kody-oshibok" / "index.html").write_text(page("Каталог кодов ошибок газовых котлов", "Проверенные коды ошибок газовых котлов с привязкой к серии оборудования.", catalog_body, BASE + "/kody-oshibok/"), encoding="utf-8")

    for e in errors:
        slug = esc(e["slug"])
        brand, model, code = esc(e.get("brand")), esc(e.get("model")), esc(e.get("code"))
        title, description = esc(e.get("title")), esc(e.get("description"))
        user_action = esc(e.get("user_action"))
        source_url, source_name = esc(e.get("source_url")), esc(e.get("source_name", "Руководство производителя"))
        brand_slug = next((b[0] for b in BRANDS if b[1].lower() == str(e.get("brand", "")).lower()), "proizvoditeli")
        canonical = BASE + "/kody-oshibok/" + slug + ".html"
        extra_html = ""
        q = quotes.get(e["slug"])
        if q:
            extra_html = (
                '<div class="quotebox"><div class="qhead">Дословно из руководства</div>'
                '<blockquote class="qtext">' + esc(q.get("text", "")) + "</blockquote>"
                '<div class="qsrc">' + esc(e.get("source_name", "Руководство производителя")) + ", " + esc(q.get("page", "")) + "</div></div>"
            )
        exc_file = SITE / "assets" / "excerpts" / (slug + ".webp")
        if slug in EXCERPT_DEFS and exc_file.exists():
            exc_brand, exc_pg = EXCERPT_DEFS[slug][0], EXCERPT_DEFS[slug][1]
            extra_html += (
                f'<figure class="excerpt"><img src="/oshibkikotla/assets/excerpts/{slug}.webp" alt="Фрагмент официального руководства: ошибка {code}" loading="lazy">'
                f'<figcaption>Фрагмент документа «{source_name}», стр. {exc_pg}. Фрагмент приведён для сверки кода; полное руководство — по ссылке ниже.</figcaption></figure>'
            )
        cover_key = "vaillant-ecotec" if slug.startswith("ecotec") else ("vaillant-tec" if brand_slug == "vaillant" else brand_slug)
        if brand_slug == "baxi":
            cover_key = "baxi-luna3" if slug.startswith("luna3") else ("baxi-main5" if slug.startswith("main5") else "baxi-slim2")
        if slug == "egis-plus-108":
            cover_key = "ariston-egis-plus"
        if slug == "gepard-f28":
            cover_key = "protherm-gepard"
        if cover_key in COVERS:
            cover_ext = "svg" if cover_key == "protherm-gepard" else "webp"
            extra_html += (
                '<div class="verifybox">&#9888;&#65039; <strong>Обязательно сверьте!</strong> Один и тот же код у разных серий означает разные неисправности. '
                "Сверьте название модели своего котла с обложкой руководства ниже и откройте свою инструкцию, прежде чем выполнять действия.</div>"
                f'<figure class="cover"><img src="/oshibkikotla/assets/covers/{cover_key}.{cover_ext}" alt="Иллюстрация к карточке {brand} {model}" loading="lazy"><figcaption>Иллюстрация серии {brand} {model}; это справочная обложка, не схема устройства.</figcaption></figure>'
            )
        related_html = ""
        if e["slug"] == "gepard-f28":
            related_html = """
<h2>Что именно подтверждает руководство</h2>
<p>В приложении C.2 F.28 описан как невозможность выполнить розжиг. Там же указано, что после трех неудачных попыток котел переходит в режим неисправности. Это не расшифровка конкретной детали и не основание самостоятельно разбирать котел.</p>
<h2>Не переносите F.28 на другие модели Protherm</h2>
<p>Эта карточка относится к Gepard 23 MTV (H-RU). Для других серий значение и разрешенные действия нужно сверять с их собственными руководствами. Например, на сайте отдельно представлены материалы по <a href="/oshibkikotla/kody-oshibok/panther-f20.html">Protherm Panther F.20</a> и <a href="/oshibkikotla/kody-oshibok/panther-f22.html">Protherm Panther F.22</a>; они не описывают ошибку F.28 на Gepard.</p>
"""
        if e["slug"] == "egis-plus-108":
            related_html = """
<h2>Err 108, Fill 108 и ошибка 108: одно ли это?</h2>
<p>В руководстве EGIS PLUS 24 используется обозначение <strong>Err/108</strong>. Запросы «Fill 108» и «котёл Ariston ошибка 108» относятся к поиску этой индикации, но не расширяют область применимости карточки: подтверждение сделано только для EGIS PLUS 24 FF.</p>
<h2>Почему не указано одно универсальное давление</h2>
<p>В том же руководстве на странице 5 для холодной системы указан диапазон 0,6–1,5 бар, а в описании защитной остановки на странице 7 — 1–1,5 бар. Мы не выбираем одно значение вместо другого. Перед подпиткой сверьтесь с экземпляром инструкции, поставленным именно с вашим котлом, либо обратитесь в сервис.</p>
<p>У Ariston CLAS EVO есть отдельная карточка <a href="/oshibkikotla/kody-oshibok/clasevo-108.html">ошибка 108 на котлах CLAS EVO</a>. Её нельзя автоматически применять к EGIS PLUS 24.</p>
"""
        body = f"""
<p class="muted"><a href="/oshibkikotla/">Главная</a> / <a href="/oshibkikotla/{brand_slug}/">{brand}</a> / {model}</p>
<h1>Ошибка {code} на котле {brand} {model}</h1>
<p class="lead">{title}. Расшифровка приведена для серии {model}; у других моделей {brand} значение кода может отличаться.</p>
{extra_html}
<h2>Что означает ошибка {code}</h2><p>{description}</p>
<h2>Что может сделать пользователь</h2><p>{user_action}</p>
{related_html}
<table><tbody><tr><th>Производитель</th><td>{brand}</td></tr><tr><th>Серия</th><td>{model}</td></tr><tr><th>Код</th><td>{code}</td></tr><tr><th>Статус проверки</th><td>Сверено с руководством производителя</td></tr><tr><th>Дата проверки</th><td>{esc(e["verified_at"])}</td></tr></tbody></table>
<h2>Официальный источник</h2><p><a href="{source_url}" rel="nofollow noopener">{source_name} (PDF)</a></p>
<div class="notice">Не снимайте защитные блокировки, не регулируйте газовый клапан и не ремонтируйте электрические узлы самостоятельно. При повторной ошибке обратитесь в авторизованный сервис.</div>
<p><a href="/oshibkikotla/{brand_slug}/">Все проверенные ошибки {brand}</a></p>
"""
        (SITE / "kody-oshibok" / (slug + ".html")).write_text(page(
            f"{brand} {model}: ошибка {code} — расшифровка",
            f"Что означает ошибка {code} на котле {brand} {model}. Значение кода, разрешённые действия пользователя и ссылка на официальное руководство.",
            body, canonical
        ), encoding="utf-8")

    urls = [BASE + "/", BASE + "/kody-oshibok/"]
    urls += [BASE + "/" + slug + "/" for slug, _, _ in active_brands]
    urls += [BASE + "/kody-oshibok/" + e["slug"] + ".html" for e in errors]
    urls += build_series_pages(ROOT, SITE, BASE, page, esc)
    urls += build_articles(ROOT, SITE, BASE, page, esc)
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{html.escape(u)}</loc></url>\n" for u in urls) + "</urlset>\n"
    (SITE / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (SITE / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: " + BASE + "/sitemap.xml\n", encoding="utf-8")
    print(f"Сайт собран: {len(urls)} URL; проверенных карточек ошибок: {len(errors)}; найдено материалов в очереди: {len(discovered.get('items', []))}")


if __name__ == "__main__":
    main()
