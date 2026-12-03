"""Сборка статичных страниц сайта из tools/models.json.

Запуск из корня репозитория:  python3 tools/build_site.py

Что делает:
  * models/<slug>/index.html — отдельная страница на каждую модель
    (свой title, description, canonical, Schema.org Product, характеристики в HTML);
  * index.html — карточки каталога и список моделей в форме (между метками BUILD:...);
  * sitemap.xml.

Модели правятся только в tools/models.json, потом этот скрипт запускается заново.
"""

import html
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image

from icons import convert_html

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jac-motors.uz"
PHONE_HREF = "+998712007711"
PHONE_TEXT = "71 200 77 11"
ADDRESS = "Ташкентская область, г. Ангрен, ул. Охангарон, 107"

CAT_NAMES = {
    "crossovers": "Кроссоверы",
    "sedans": "Седаны",
    "pickups": "Пикапы",
    "minivans": "Минивэны",
    "commercial": "Коммерческие",
}

e = html.escape


def price_number(price: str) -> int:
    return int(re.sub(r"\D", "", price))


def img_size(path: Path):
    with Image.open(path) as im:
        return im.size


# --------------------------------------------------------------------------
# Общие куски разметки
# --------------------------------------------------------------------------

def head(title, desc, canonical, og_type, og_image, extra=""):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{e(title)}</title>
    <meta name="description" content="{e(desc)}">
    <link rel="canonical" href="{canonical}">
    <meta property="og:type" content="{og_type}">
    <meta property="og:locale" content="ru_RU">
    <meta property="og:site_name" content="JAC MOTORS ANGREN">
    <meta property="og:title" content="{e(title)}">
    <meta property="og:description" content="{e(desc)}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:image" content="{og_image}">
    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{e(title)}">
    <meta name="twitter:description" content="{e(desc)}">
    <meta name="twitter:image" content="{og_image}">
    <script src="/js/https.js"></script>
    <link rel="icon" href="/jac-motors-logo.png" sizes="32x32"><link rel="apple-touch-icon" href="/jac-motors-logo.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="/css/style.css">
{extra}</head>
<body>
"""


def header(active="models"):
    def cls(name):
        return "nav-link active" if name == active else "nav-link"
    return f"""<header class="header scrolled" id="header"><div class="container header-inner">
    <a href="/" class="logo"><img src="/logo-nav.webp" alt="JAC MOTORS ANGREN" class="logo-light" width="224" height="106"></a>
    <nav class="nav" id="nav"><div class="nav-body"><ul class="nav-list">
        <li><a href="/#home" class="{cls('home')}"><i class="fas fa-home"></i> Главная</a></li>
        <li><a href="/#models" class="{cls('models')}"><i class="fas fa-car"></i> Модели</a></li>
        <li><a href="/#about" class="nav-link"><i class="fas fa-building"></i> О нас</a></li>
        <li><a href="/#services" class="nav-link"><i class="fas fa-tools"></i> Сервис</a></li>
        <li><a href="/#contact" class="nav-link"><i class="fas fa-envelope"></i> Контакты</a></li>
    </ul></div><div class="nav-footer"><a href="tel:{PHONE_HREF}" class="nav-phone-btn"><i class="fas fa-phone-alt"></i> {PHONE_TEXT}</a><div class="nav-socials"><a href="https://t.me/JacMotors_Angren" target="_blank" rel="noopener" aria-label="Telegram"><i class="fab fa-telegram-plane"></i></a><a href="https://www.instagram.com/jacmotors_angren/" target="_blank" rel="noopener" aria-label="Instagram"><i class="fab fa-instagram"></i></a><a href="mailto:jacmotorsangren@gmail.com" aria-label="Email"><i class="fas fa-envelope"></i></a></div></div></nav>
    <div class="header-right"><a href="tel:{PHONE_HREF}" class="header-phone"><i class="fas fa-phone-alt"></i> +998 {PHONE_TEXT}</a><button type="button" class="hamburger" id="hamburger" aria-label="Меню"></button></div>
</div></header>
"""


def footer(models):
    links = "".join(
        f'<li><a href="/models/{m["slug"]}/">{e(m["name"])}</a></li>' for m in models
    )
    return f"""<footer class="footer"><div class="container">
    <div class="footer-grid">
        <div class="footer-col footer-brand"><img src="/logo-nav.webp" alt="JAC" width="68" height="32" style="height:32px;width:auto;margin-bottom:12px;filter:brightness(0)invert(1)"><p>Официальный дилер JAC в Узбекистане. Салон и сервис в Ангрене.</p></div>
        <div class="footer-col"><h4>Модели</h4><ul>{links}</ul></div>
        <div class="footer-col"><h4>Контакты</h4><ul class="footer-contacts"><li><i class="fas fa-phone-alt"></i> <a href="tel:{PHONE_HREF}">{PHONE_TEXT}</a></li><li><i class="fas fa-envelope"></i> <a href="mailto:jacmotorsangren@gmail.com">jacmotorsangren@gmail.com</a></li><li><i class="fas fa-map-marker-alt"></i> {ADDRESS}</li></ul></div>
    </div>
    <div class="footer-bottom"><p>&copy; {date.today().year} JAC MOTORS ANGREN · <a href="/privacy.html">Политика конфиденциальности</a></p></div>
</div></footer>
"""


def consent_block():
    return (
        '<label class="form-consent"><input type="checkbox" name="consent" required><span>'
        'Я согласен на обработку персональных данных согласно '
        '<a href="/privacy.html" target="_blank" rel="noopener">политике конфиденциальности</a></span></label>'
    )


# --------------------------------------------------------------------------
# Страница модели
# --------------------------------------------------------------------------

def model_page(m, models):
    slug = m["slug"]
    url = f"{SITE}/models/{slug}/"
    img = ROOT / "images" / "cars" / f"{slug}.webp"
    w, h = img_size(img)
    img_url = f"{SITE}/images/cars/{slug}.webp"
    price_num = price_number(m["price"])

    title = f'{m["name"]} в Ангрене — цена {m["price"]}, характеристики | JAC MOTORS ANGREN'
    desc = (
        f'{m["name"]} ({m["tag"][0].lower() + m["tag"][1:]}) у официального дилера JAC в Ангрене: '
        f'цена {m["price"]}, характеристики, кредит и тест-драйв. Звоните: {PHONE_TEXT}.'
    )

    product = {
        "@context": "https://schema.org",
        "@type": "Product",
        "name": m["name"],
        "brand": {"@type": "Brand", "name": "JAC"},
        "category": m["tag"],
        "description": m["desc"],
        "image": img_url,
        "url": url,
        "offers": {
            "@type": "Offer",
            "price": price_num,
            "priceCurrency": "UZS",
            "availability": "https://schema.org/InStock",
            "url": url,
            "seller": {"@type": "AutoDealer", "name": "JAC MOTORS ANGREN", "url": SITE + "/"},
        },
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Модели", "item": SITE + "/#models"},
            {"@type": "ListItem", "position": 3, "name": m["name"], "item": url},
        ],
    }
    ld = (
        f'    <script type="application/ld+json">{json.dumps(product, ensure_ascii=False)}</script>\n'
        f'    <script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>\n'
    )

    specs = "".join(
        f'<div class="cp-spec"><span class="spec-label">{e(k)}</span><span class="spec-value">{e(v)}</span></div>'
        for k, v in m["specs"]
    )
    others = [o for o in models if o["slug"] != slug and o["category"] == m["category"]][:3]
    if len(others) < 3:
        others += [o for o in models if o["slug"] != slug and o not in others][: 3 - len(others)]
    other_cards = "".join(
        f'<a class="cp-other" href="/models/{o["slug"]}/"><img src="/images/cars/{o["slug"]}-card.webp" '
        f'alt="{e(o["name"])}" width="640" height="400" loading="lazy"><span>{e(o["name"])}</span>'
        f'<small>{e(o["price"])}</small></a>'
        for o in others
    )

    return (
        head(title, desc, url, "product", img_url, ld)
        + header()
        + f"""
<main class="car-page"><div class="cp-hero">
    <nav class="cp-crumbs" aria-label="Навигация"><a href="/">Главная</a> / <a href="/#models">Модели</a> / <span>{e(m["name"])}</span></nav>
    <h1>{e(m["name"])}</h1>
    <div class="cp-tag">{e(m["tag"])}</div>
    <div class="cp-price">{e(m["price"])}</div>
    <div class="cp-actions"><a href="tel:{PHONE_HREF}" class="btn btn-primary"><i class="fas fa-phone-alt"></i> Позвонить</a><a href="#lead" class="btn btn-glass">Заявка на тест-драйв</a></div>
</div>
<div class="cp-content"><div class="cp-card">
    <img class="cp-image" src="/images/cars/{slug}.webp" alt="{e(m['name'])} — {e(m["tag"][0].lower() + m["tag"][1:])}, фото" width="{w}" height="{h}" fetchpriority="high">
    <h2>Описание и характеристики {e(m["name"])}</h2>
    <p>{e(m["desc"])}</p>
    <div class="cp-specs">{specs}</div>
    <h2 id="lead" style="margin-top:32px">Заявка на {e(m["name"])}</h2>
    <form class="contact-form cp-form" id="contactForm" method="post" action="#">
        <input type="hidden" name="model" value="{e(m['name'])}">
        <div class="form-row"><div class="form-group"><input type="text" name="name" autocomplete="name" placeholder="Ваше имя" required></div><div class="form-group"><input type="tel" name="phone" autocomplete="tel" placeholder="Номер телефона" required></div></div>
        <div class="form-group"><textarea name="comment" placeholder="Комментарий (необязательно)" rows="2"></textarea></div>
        {consent_block()}
        <button type="submit" class="btn btn-primary btn-block">Отправить заявку <i class="fas fa-paper-plane"></i></button>
    </form>
    <h2 style="margin-top:40px">Другие модели</h2>
    <div class="cp-others">{other_cards}</div>
</div></div></main>
"""
        + footer(models)
        + '<script src="/js/main.js"></script>\n</body>\n</html>\n'
    )


# --------------------------------------------------------------------------
# Главная: карточки и список моделей в форме
# --------------------------------------------------------------------------

def replace_block(text, name, content):
    pattern = re.compile(rf"(<!-- BUILD:{name} -->).*?(<!-- /BUILD:{name} -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"в index.html нет меток BUILD:{name}")
    return pattern.sub(lambda mo: mo.group(1) + "\n" + content + "\n" + mo.group(2), text)


def build_index(models):
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    cards = "\n".join(
        f'<div class="model-card" data-cat="{m["category"]}"><div class="model-img">'
        f'<img src="images/cars/{m["slug"]}-card.webp" alt="{e(m["name"])} — {e(m["tag"][0].lower() + m["tag"][1:])}" '
        f'width="640" height="400" loading="lazy"></div><div class="model-info"><h3>{e(m["name"])}</h3>'
        f'<p>{e(m["price"])}</p><a href="/models/{m["slug"]}/" class="model-link">Подробнее '
        f'<i class="fas fa-arrow-right"></i></a></div></div>'
        for m in models
    )
    options = "".join(f"<option>{e(m['name'])}</option>" for m in models)
    text = replace_block(text, "cards", cards)
    text = replace_block(text, "options", options)
    text = convert_html(text)
    path.write_text(text, encoding="utf-8")


def build_sitemap(models):
    today = date.today().isoformat()
    urls = [(SITE + "/", "1.0")] + [(f"{SITE}/models/{m['slug']}/", "0.8") for m in models]
    urls.append((SITE + "/privacy.html", "0.2"))
    body = "".join(
        f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{p}</priority></url>\n" for u, p in urls
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n",
        encoding="utf-8",
    )


def privacy_page(models):
    url = SITE + "/privacy.html"
    body = f"""
<main class="legal">
    <h1>Политика конфиденциальности</h1>
    <p>Эта политика описывает, какие персональные данные собирает сайт jac-motors.uz
    (далее — «Сайт», «мы») автосалона JAC MOTORS ANGREN и как они используются.
    Политика составлена в соответствии с Законом Республики Узбекистан
    «О персональных данных» № ЗРУ-547.</p>

    <h2>1. Какие данные мы собираем</h2>
    <ul>
        <li>имя;</li>
        <li>номер телефона;</li>
        <li>интересующая модель автомобиля и комментарий, если вы их указали.</li>
    </ul>
    <p>Данные передаются только когда вы сами отправляете форму заявки.</p>

    <h2>2. Зачем мы их используем</h2>
    <p>Чтобы связаться с вами по заявке: проконсультировать, записать на тест-драйв,
    рассчитать кредит или сервисное обслуживание. Мы не рассылаем рекламу без вашего
    отдельного согласия и не продаём данные третьим лицам.</p>

    <h2>3. Как хранятся данные</h2>
    <p>Заявка передаётся менеджерам автосалона через защищённое соединение (HTTPS)
    в рабочий Telegram-чат. Данные хранятся не дольше, чем нужно для обработки заявки
    и выполнения требований законодательства.</p>

    <h2>4. Аналитика</h2>
    <p>Сайт может использовать сервисы веб-аналитики (Google Analytics, Яндекс Метрика),
    которые собирают обезличенные данные о посещениях: страницы, устройство, источник перехода.
    Эти данные не позволяют установить вашу личность.</p>

    <h2>5. Ваши права</h2>
    <p>Вы можете в любой момент запросить, исправить или удалить свои данные, а также
    отозвать согласие на их обработку: позвоните по телефону
    <a href="tel:{PHONE_HREF}">{PHONE_TEXT}</a> или напишите на
    <a href="mailto:jacmotorsangren@gmail.com">jacmotorsangren@gmail.com</a>.</p>

    <h2>6. Контакты</h2>
    <p>JAC MOTORS ANGREN, {ADDRESS}.</p>
</main>
"""
    return (
        head("Политика конфиденциальности | JAC MOTORS ANGREN",
             "Как сайт JAC MOTORS ANGREN обрабатывает персональные данные из заявок.",
             url, "website", SITE + "/images/jac-angren-social.jpg")
        + header(active="")
        + body
        + footer(models)
        + '<script src="/js/main.js"></script>\n</body>\n</html>\n'
    )


def main():
    models = json.loads((ROOT / "tools" / "models.json").read_text(encoding="utf-8"))
    cats = {m["category"] for m in models} - set(CAT_NAMES)
    if cats:
        raise SystemExit(f"неизвестные категории: {cats}")
    for m in models:
        out = ROOT / "models" / m["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(convert_html(model_page(m, models)), encoding="utf-8")
    (ROOT / "privacy.html").write_text(convert_html(privacy_page(models)), encoding="utf-8")
    build_index(models)
    build_sitemap(models)
    print(f"готово: {len(models)} страниц моделей, index.html, sitemap.xml")


if __name__ == "__main__":
    main()
