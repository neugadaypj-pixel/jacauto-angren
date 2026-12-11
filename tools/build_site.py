"""Сборка статичных страниц сайта (русская и узбекская версии).

Запуск из корня репозитория:  python3 tools/build_site.py

Источники:
  tools/models.json     — модели (русский текст, цена, категория);
  tools/models_uz.json  — узбекские тексты моделей (tag, desc, specs);
  tools/i18n_uz.py      — перевод главной и общих элементов на узбекский;
  index.html            — русская главная, правится руками (карточки — между метками BUILD:...).

Результат:
  models/<slug>/index.html, uz/models/<slug>/index.html — страницы моделей;
  index.html (карточки, список моделей), uz/index.html — главные;
  privacy.html, uz/privacy.html; sitemap.xml.
"""

import html
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image

from i18n_uz import MODEL_NAMES_UZ, PRIVACY_UZ, UI, translate_html
from icons import convert_html

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://jac-motors.uz"
PHONE_HREF = "+998712007711"
PHONE_TEXT = "71 200 77 11"
LANGS = ("ru", "uz")

e = html.escape


def prefix(lang):
    return "" if lang == "ru" else "/uz"


def page_url(lang, path):
    """path — путь страницы без языкового префикса, например '/models/t9/'."""
    return SITE + prefix(lang) + path


def price_number(price: str) -> int:
    return int(re.sub(r"\D", "", price))


BADGE = {"ru": "Новинка", "uz": "Yangi"}
# Шрифты лежат в /fonts; заранее грузим тот набор букв, которым написана страница.
FONT_SUBSET = {"ru": "cyrillic", "uz": "latin"}
PRICE_ON_REQUEST = {"ru": "Цена по запросу", "uz": "Narxi soʻrov boʻyicha"}


def price_text(m, lang):
    """Цена для показа; "hide_price": true в models.json прячет цену («по запросу»)."""
    if m.get("hide_price"):
        return PRICE_ON_REQUEST[lang]
    return m["price"] if lang == "ru" else m["price"].replace("сум", "soʻm")


def lower_first(s):
    return s[0].lower() + s[1:]


def img_size(path: Path):
    with Image.open(path) as im:
        return im.size


def localized(m, lang, uz_data):
    """Модель с полями на нужном языке."""
    if lang == "ru":
        return m
    u = uz_data[m["slug"]]
    return {**m, "name": MODEL_NAMES_UZ.get(m["slug"], m["name"]), "tag": u["tag"],
            "desc": u["desc"], "specs": u["specs"], "price": price_text(m, "uz")}


# --------------------------------------------------------------------------
# Общие куски разметки
# --------------------------------------------------------------------------

def alternates(path):
    return (
        f'    <link rel="alternate" hreflang="ru" href="{page_url("ru", path)}">\n'
        f'    <link rel="alternate" hreflang="uz" href="{page_url("uz", path)}">\n'
        f'    <link rel="alternate" hreflang="x-default" href="{page_url("ru", path)}">\n'
    )


def head(lang, path, title, desc, og_type, og_image, extra=""):
    t = UI[lang]
    canonical = page_url(lang, path)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{e(title)}</title>
    <meta name="description" content="{e(desc)}">
    <link rel="canonical" href="{canonical}">
{alternates(path)}    <meta property="og:type" content="{og_type}">
    <meta property="og:locale" content="{t['og_locale']}">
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
    <link rel="preload" href="/fonts/nunito-{FONT_SUBSET[lang]}.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="preload" href="/fonts/rubik-{FONT_SUBSET[lang]}.woff2" as="font" type="font/woff2" crossorigin>
    <script>matchMedia("(prefers-reduced-motion: reduce)").matches||document.documentElement.classList.add("lv-motion")</script>
    <link rel="stylesheet" href="/css/style.css?v=20261211">
    <link rel="stylesheet" href="/css/live.css?v=20">
{extra}</head>
<body>
"""


def lang_switch(lang, path):
    other = "uz" if lang == "ru" else "ru"
    return (f'<a href="{prefix(other)}{path}" class="lang-switch" hreflang="{other}" lang="{other}">'
            f'{UI[other]["lang_label"]}</a>')


def header(lang, path, active="models"):
    t = UI[lang]
    p = prefix(lang)

    def cls(name):
        return "nav-link active" if name == active else "nav-link"
    return f"""<header class="header scrolled" id="header"><div class="container header-inner">
    <a href="{p}/" class="logo"><img src="/logo-nav.webp" alt="JAC MOTORS ANGREN" class="logo-light" width="224" height="106"></a>
    <nav class="nav" id="nav"><div class="nav-body"><ul class="nav-list">
        <li><a href="{p}/#home" class="{cls('home')}"><i class="fas fa-home"></i> {t['nav_home']}</a></li>
        <li><a href="{p}/#models" class="{cls('models')}"><i class="fas fa-car"></i> {t['nav_models']}</a></li>
        <li><a href="{p}/#about" class="nav-link"><i class="fas fa-building"></i> {t['nav_about']}</a></li>
        <li><a href="{p}/#services" class="nav-link"><i class="fas fa-tools"></i> {t['nav_services']}</a></li>
        <li><a href="{p}/#contact" class="nav-link"><i class="fas fa-envelope"></i> {t['nav_contact']}</a></li>
    </ul></div><div class="nav-footer"><a href="tel:{PHONE_HREF}" class="nav-phone-btn"><i class="fas fa-phone-alt"></i> {PHONE_TEXT}</a><div class="nav-socials"><a href="https://t.me/JacMotors_Angren" target="_blank" rel="noopener" aria-label="Telegram"><i class="fab fa-telegram-plane"></i></a><a href="https://www.instagram.com/jacmotors_angren/" target="_blank" rel="noopener" aria-label="Instagram"><i class="fab fa-instagram"></i></a><a href="mailto:jacmotorsangren@gmail.com" aria-label="Email"><i class="fas fa-envelope"></i></a></div></div></nav>
    <div class="header-right">{lang_switch(lang, path)}<a href="tel:{PHONE_HREF}" class="header-phone"><i class="fas fa-phone-alt"></i> +998 {PHONE_TEXT}</a><button type="button" class="hamburger" id="hamburger" aria-label="{t['menu']}" aria-controls="nav" aria-expanded="false"></button></div>
</div></header>
"""


def footer(lang, models):
    t = UI[lang]
    p = prefix(lang)
    links = "".join(f'<li><a href="{p}/models/{m["slug"]}/">{e(m["name"])}</a></li>' for m in models)
    return f"""<footer class="footer"><div class="container">
    <div class="footer-grid">
        <div class="footer-col footer-brand"><img src="/logo-nav.webp" alt="JAC" width="68" height="32" style="height:32px;width:auto;margin-bottom:12px;filter:brightness(0)invert(1)"><p>{t['footer_about']}</p></div>
        <div class="footer-col"><h4>{t['nav_models']}</h4><ul>{links}</ul></div>
        <div class="footer-col"><h4>{t['nav_contact']}</h4><ul class="footer-contacts"><li><i class="fas fa-phone-alt"></i> <a href="tel:{PHONE_HREF}">{PHONE_TEXT}</a></li><li><i class="fas fa-envelope"></i> <a href="mailto:jacmotorsangren@gmail.com">jacmotorsangren@gmail.com</a></li><li><i class="fas fa-map-marker-alt"></i> {t['address']}</li></ul></div>
    </div>
    <div class="footer-bottom"><p>&copy; {date.today().year} JAC MOTORS ANGREN · <a href="{p}/privacy.html">{t['privacy']}</a></p></div>
</div></footer>
"""


def consent_block(lang):
    return (f'<label class="form-consent"><input type="checkbox" name="consent" required>'
            f'<span>{UI[lang]["consent_html"].format(url=prefix(lang) + "/privacy.html")}</span></label>')


def scripts():
    return '<script src="/js/main.js?v=4"></script><script src="/js/live.js?v=10"></script>\n</body>\n</html>\n'


# --------------------------------------------------------------------------
# Страница модели
# --------------------------------------------------------------------------

def model_page(lang, m, models):
    t = UI[lang]
    p = prefix(lang)
    slug = m["slug"]
    path = f"/models/{slug}/"
    url = page_url(lang, path)
    w, h = img_size(ROOT / "images" / "cars" / f"{slug}.webp")
    img_url = f"{SITE}/images/cars/{slug}.webp"

    shown = {"ru": "по запросу", "uz": "soʻrov boʻyicha"}[lang] if m.get("hide_price") else m["price"]
    title = t["model_title"].format(name=m["name"], price=shown)
    desc = t["model_desc"].format(name=m["name"], tag=lower_first(m["tag"]), price=shown, phone=PHONE_TEXT)
    offer = {"@type": "Offer", "availability": "https://schema.org/InStock", "url": url,
             "seller": {"@type": "AutoDealer", "name": "JAC MOTORS ANGREN", "url": SITE + p + "/"}}
    if not m.get("hide_price"):
        offer = {"@type": "Offer", "price": price_number(m["price"]), "priceCurrency": "UZS", **{
            k: v for k, v in offer.items() if k != "@type"}}

    product = {
        "@context": "https://schema.org", "@type": "Product", "name": m["name"],
        "brand": {"@type": "Brand", "name": "JAC"}, "category": m["tag"], "description": m["desc"],
        "image": img_url, "url": url,
        "offers": offer,
    }
    crumbs = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": t["nav_home"], "item": SITE + p + "/"},
            {"@type": "ListItem", "position": 2, "name": t["nav_models"], "item": SITE + p + "/#models"},
            {"@type": "ListItem", "position": 3, "name": m["name"], "item": url},
        ],
    }
    ld = (f'    <script type="application/ld+json">{json.dumps(product, ensure_ascii=False)}</script>\n'
          f'    <script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>\n')

    specs = "".join(
        f'<div class="cp-spec"><span class="spec-label">{e(k)}</span><span class="spec-value">{e(v)}</span></div>'
        for k, v in m["specs"]
    )
    others = [o for o in models if o["slug"] != slug and o["category"] == m["category"]][:3]
    if len(others) < 3:
        others += [o for o in models if o["slug"] != slug and o not in others][: 3 - len(others)]
    other_cards = "".join(
        f'<a class="cp-other" href="{p}/models/{o["slug"]}/"><img src="/images/cars/{o["slug"]}-card.webp" '
        f'alt="{e(o["name"])}" width="640" height="400" loading="lazy"><span>{e(o["name"])}</span>'
        f'<small>{e(o["price"])}</small></a>'
        for o in others
    )

    return (
        head(lang, path, title, desc, "product", img_url, ld)
        + header(lang, path)
        + f"""
<main class="car-page"><div class="cp-hero">
    <nav class="cp-crumbs" aria-label="{t['crumbs']}"><a href="{p}/">{t['nav_home']}</a> / <a href="{p}/#models">{t['nav_models']}</a> / <span>{e(m["name"])}</span></nav>
    <h1>{e(m["name"])}</h1>
    <div class="cp-tag">{e(m["tag"])}</div>
    <div class="cp-price">{e(m["price"])}</div>
    <div class="cp-actions"><a href="tel:{PHONE_HREF}" class="btn btn-primary"><i class="fas fa-phone-alt"></i> {t['call']}</a><a href="#lead" class="btn btn-glass">{t['test_drive_btn']}</a></div>
</div>
<div class="cp-content"><div class="cp-card">
    <img class="cp-image" src="/images/cars/{slug}.webp" alt="{e(t['img_alt'].format(name=m['name'], tag=lower_first(m['tag'])))}" width="{w}" height="{h}" fetchpriority="high">
    <h2>{t['specs_title'].format(name=e(m["name"]))}</h2>
    <p>{e(m["desc"])}</p>
    <div class="cp-specs">{specs}</div>
    <h2 id="lead" style="margin-top:32px">{t['lead_title'].format(name=e(m["name"]))}</h2>
    <form class="contact-form cp-form" id="contactForm" method="post" action="#">
        <input type="hidden" name="model" value="{e(m['name'])}">
        <div class="form-row"><div class="form-group"><input type="text" name="name" autocomplete="name" placeholder="{t['ph_name']}" required></div><div class="form-group"><input type="tel" name="phone" autocomplete="tel" placeholder="{t['ph_phone']}" required></div></div>
        <div class="form-group"><textarea name="comment" placeholder="{t['ph_comment_opt']}" rows="2"></textarea></div>
        {consent_block(lang)}
        <button type="submit" class="btn btn-primary btn-block">{t['send_lead']} <i class="fas fa-paper-plane"></i></button>
    </form>
    <h2 style="margin-top:40px">{t['other_models']}</h2>
    <div class="cp-others">{other_cards}</div>
</div></div></main>
"""
        + footer(lang, models)
        + scripts()
    )


def privacy_page(lang, models):
    t = UI[lang]
    body = PRIVACY_UZ if lang == "uz" else PRIVACY_RU
    body = body.format(phone_href=PHONE_HREF, phone=PHONE_TEXT, address=t["address"])
    return (
        head(lang, "/privacy.html", t["privacy"] + " | JAC MOTORS ANGREN", t["privacy_desc"],
             "website", SITE + "/images/jac-angren-social.jpg")
        + header(lang, "/privacy.html", active="")
        + f'\n<main class="legal">{body}</main>\n'
        + footer(lang, models)
        + scripts()
    )


PRIVACY_RU = """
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
    <a href="tel:{phone_href}">{phone}</a> или напишите на
    <a href="mailto:jacmotorsangren@gmail.com">jacmotorsangren@gmail.com</a>.</p>

    <h2>6. Контакты</h2>
    <p>JAC MOTORS ANGREN, {address}.</p>
"""


# --------------------------------------------------------------------------
# Главная
# --------------------------------------------------------------------------

def replace_block(text, name, content):
    pattern = re.compile(rf"(<!-- BUILD:{name} -->).*?(<!-- /BUILD:{name} -->)", re.S)
    if not pattern.search(text):
        raise SystemExit(f"в index.html нет меток BUILD:{name}")
    return pattern.sub(lambda mo: mo.group(1) + "\n" + content + "\n" + mo.group(2), text)


SPEC_KEYS = {
    "power": ("Мощность", "Мощность электромотора", "Quvvat", "Elektromotor quvvati"),
    "engine": ("Двигатель", "Dvigatel"),
    "seats": ("Количество мест", "Oʻrinlar soni"),
    "load": ("Грузоподъёмность", "Yuk koʻtarish"),
    "drive": ("Привод", "Yuritma"),
}


def spec_short(m, lang):
    """Короткая строка характеристик для карточки: мощность · двигатель · места/груз/привод."""
    s = dict(m["specs"])
    get = lambda k: next((s[x] for x in SPEC_KEYS[k] if x in s), "")
    tidy = lambda v: re.sub(r"\s*\(.*?\)", "", v).replace(" бензин", "").replace(" benzin", "").replace(" + электромотор", " + электро").strip()
    parts = [tidy(get("power")), tidy(get("engine"))]
    if get("seats"):
        n = int((re.match(r"\s*(\d+)", get("seats")) or [0, 0])[1])
        if lang == "uz":
            parts.append(f"{n} oʻrin")
        else:
            parts.append(f"{n} места" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else f"{n} мест")
    elif get("load"):
        parts.append(tidy(get("load")))
    elif get("drive"):
        parts.append(tidy(get("drive")))
    return " · ".join(x for x in parts if x)


# Группы в списке «Выберите модель» — в том же порядке, что и вкладки каталога
OPTION_GROUPS = [
    ("crossovers", {"ru": "Кроссоверы", "uz": "Krossoverlar"}),
    ("sedans", {"ru": "Седаны", "uz": "Sedanlar"}),
    ("pickups", {"ru": "Пикапы", "uz": "Pikaplar"}),
    ("minivans", {"ru": "Минивэны", "uz": "Minivenlar"}),
    ("commercial", {"ru": "Коммерческие", "uz": "Tijorat"}),
]


# Плитки фильтра над каталогом: фото машины этого типа и число моделей
TAB_PHOTO = {"crossovers": "js8", "sedans": "j7", "pickups": "t8", "minivans": "rf8", "commercial": "x200b"}
TAB_ALL = {"ru": "Все модели", "uz": "Barcha modellar"}
THUMB_BOX = (176, 88)  # 88×44 на экране, ×2 для чётких экранов


def make_thumb(slug):
    """images/cars/<slug>-thumb.webp — машина без белых полей, вписана в THUMB_BOX."""
    src = ROOT / "images" / "cars" / f"{slug}-card.webp"
    out = ROOT / "images" / "cars" / f"{slug}-thumb.webp"
    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return
    with Image.open(src) as im:
        im = im.convert("RGB")
        mask = im.point(lambda v: 255 if v < 245 else 0).convert("L")
        box = mask.getbbox() or (0, 0, *im.size)
        car = im.crop(box)
        car.thumbnail(THUMB_BOX, Image.LANCZOS)
        canvas = Image.new("RGB", THUMB_BOX, (255, 255, 255))
        canvas.paste(car, ((THUMB_BOX[0] - car.width) // 2, (THUMB_BOX[1] - car.height) // 2))
        canvas.save(out, "WEBP", quality=82, method=6)


def tabs_html(lang, models):
    chips = [f'<button type="button" class="cat-chip active" data-filter="all" aria-pressed="true">'
             f'<span class="cat-pic cat-pic-all" aria-hidden="true"><b>{len(models)}</b></span>'
             f'<span class="cat-name">{TAB_ALL[lang]}</span></button>']
    for cat, label in OPTION_GROUPS:
        n = sum(1 for m in models if m["category"] == cat)
        if not n:
            continue
        slug = TAB_PHOTO[cat]
        make_thumb(slug)
        chips.append(
            f'<button type="button" class="cat-chip" data-filter="{cat}" aria-pressed="false">'
            f'<span class="cat-pic"><img src="/images/cars/{slug}-thumb.webp" alt="" width="88" height="44" loading="lazy"></span>'
            f'<span class="cat-name">{label[lang]} <i>{n}</i></span></button>')
    return "".join(chips)


def options_html(lang, models):
    """Модели для формы заявки: по группам, с ценой. В заявку уходит только название (value)."""
    known = {cat for cat, _ in OPTION_GROUPS}
    missing = [m["name"] for m in models if m["category"] not in known]
    if missing:
        raise SystemExit("нет группы для моделей в OPTION_GROUPS: " + ", ".join(missing))
    out = []
    for cat, label in OPTION_GROUPS:
        items = [m for m in models if m["category"] == cat]
        if not items:
            continue
        opts = "".join(
            f'<option value="{e(m["name"])}">{e(m["name"])} — {e(price_text(m, lang))}</option>' for m in items)
        out.append(f'<optgroup label="{label[lang]}">{opts}</optgroup>')
    return "\n".join(out)


def cards_html(lang, models):
    t = UI[lang]
    p = prefix(lang)
    return "\n".join(
        f'<div class="model-card" data-cat="{m["category"]}"><div class="model-img">'
        + (f'<span class="model-badge">{BADGE[lang]}</span>' if m.get("badge") else "") +
        f'<img src="/images/cars/{m["slug"]}-card.webp" alt="{e(m["name"])} — {e(lower_first(m["tag"]))}" '
        f'width="640" height="400" loading="lazy"></div><div class="model-info"><span class="model-cat">{e(m["tag"])}</span><h3>{e(m["name"])}</h3>'
        f'<span class="model-spec">{e(spec_short(m, lang))}</span><p>{e(m["price"])}</p><a href="{p}/models/{m["slug"]}/" class="model-link">{t["more"]} '
        f'<i class="fas fa-arrow-right"></i></a></div></div>'
        for m in models
    )


def translate_index(text, models_uz):
    """Русская главная -> узбекская: перевод из i18n_uz, затем ссылки и метаданные."""
    text = translate_html(text)
    text = text.replace('<html lang="ru">', '<html lang="uz">')
    text = text.replace('content="ru_RU"', 'content="uz_UZ"')
    text = text.replace('<link rel="canonical" href="https://jac-motors.uz/">',
                        '<link rel="canonical" href="https://jac-motors.uz/uz/">')
    text = text.replace('<meta property="og:url" content="https://jac-motors.uz/">',
                        '<meta property="og:url" content="https://jac-motors.uz/uz/">')
    text = re.sub(r'href="/(models/|privacy\.html|#)', r'href="/uz/\1', text)
    text = text.replace('<a href="/" class="logo">', '<a href="/uz/" class="logo">')
    text = text.replace(lang_switch("ru", "/"), lang_switch("uz", "/"))
    text = text.replace("&lang=ru_RU", "&lang=uz_UZ").replace('aria-label="Типы автомобилей"', 'aria-label="Avtomobil turlari"')  # язык Яндекс-карты
    text = replace_block(text, "cards", cards_html("uz", models_uz))
    text = replace_block(text, "options", options_html("uz", models_uz))
    text = replace_block(text, "tabs", tabs_html("uz", models_uz))
    left = [s for s in re.findall(r">([^<]*[А-Яа-яЁё][^<]*)<", re.sub(r"<script.*?</script>", "", text, flags=re.S))]
    if left:
        raise SystemExit("в uz/index.html остался русский текст: " + " | ".join(s.strip() for s in left[:5]))
    return text


def build_index(models, models_uz):
    path = ROOT / "index.html"
    text = path.read_text(encoding="utf-8")
    text = replace_block(text, "cards", cards_html("ru", models))
    text = replace_block(text, "options", options_html("ru", models))
    text = replace_block(text, "tabs", tabs_html("ru", models))
    text = convert_html(text)
    path.write_text(text, encoding="utf-8")
    out = ROOT / "uz" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(convert_html(translate_index(text, models_uz)), encoding="utf-8")


def build_sitemap(models):
    today = date.today().isoformat()
    paths = [("/", "1.0")] + [(f"/models/{m['slug']}/", "0.8") for m in models] + [("/privacy.html", "0.2")]
    body = ""
    for path, prio in paths:
        alt = "".join(
            f'    <xhtml:link rel="alternate" hreflang="{l}" href="{page_url(l, path)}"/>\n' for l in LANGS
        )
        for lang in LANGS:
            body += (f"  <url><loc>{page_url(lang, path)}</loc><lastmod>{today}</lastmod>"
                     f"<priority>{prio}</priority>\n{alt}  </url>\n")
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + body + "</urlset>\n",
        encoding="utf-8",
    )


def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(convert_html(text), encoding="utf-8")


def main():
    models = json.loads((ROOT / "tools" / "models.json").read_text(encoding="utf-8"))
    uz_data = json.loads((ROOT / "tools" / "models_uz.json").read_text(encoding="utf-8"))
    missing = {m["slug"] for m in models} - set(uz_data)
    if missing:
        raise SystemExit(f"нет узбекского текста для: {missing}")
    models_uz = [localized(m, "uz", uz_data) for m in models]
    models = [{**m, "price": price_text(m, "ru")} for m in models]

    for lang, ms in (("ru", models), ("uz", models_uz)):
        base = ROOT if lang == "ru" else ROOT / "uz"
        for m in ms:
            write(base / "models" / m["slug"] / "index.html", model_page(lang, m, ms))
        write(base / "privacy.html", privacy_page(lang, ms))
    build_index(models, models_uz)
    build_sitemap(models)
    print(f"готово: {len(models)} моделей × 2 языка, главные, политика, sitemap.xml")


if __name__ == "__main__":
    main()
