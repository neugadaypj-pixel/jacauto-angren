"""Три варианта редизайна всего сайта для сравнения: /preview/1/, /preview/2/, /preview/3/.

Запуск из корня репозитория:  python3 tools/build_redesigns.py

Данные моделей и цены — из tools/models.json (как и основной сайт), поэтому цены везде совпадают.
Страницы закрыты от поисковиков (noindex + Disallow: /preview/ в robots.txt).
Форма заявки отправляет в того же бота (js/rd-common.js).
"""

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
e = html.escape

PHONE_HREF = "tel:+998712007711"
PHONE = "71 200 77 11"
YMAP = "https://yandex.uz/map-widget/v1/org/jac_angren/66385640915/?ll=70.091987%2C41.007143&z=16&lang=ru_RU"
YMAP_LINK = "https://yandex.uz/maps/org/jac_angren/66385640915/"
CATS = [("commercial", "Коммерческие"), ("crossovers", "Кроссоверы"), ("sedans", "Седаны"),
        ("pickups", "Пикапы"), ("minivans", "Минивэны")]
CAT_ONE = {"commercial": "Коммерческий", "crossovers": "Кроссовер", "sedans": "Седан",
           "pickups": "Пикап", "minivans": "Минивэн"}

FONTS = {
    1: "family=Unbounded:wght@400;600;800&family=Onest:wght@400;500;600;700",
    2: "family=Exo+2:ital,wght@0,500;0,700;0,800;1,700&family=Golos+Text:wght@400;500;600;700",
    3: "family=Rubik:wght@400;500;600;700;800;900&family=Archivo:wdth,wght@125,800",
    4: "family=Manrope:wght@400;500;600;700;800&family=Archivo:wdth,wght@125,800",
}


def icon(name):
    return f'<svg class="ico" aria-hidden="true"><use href="/images/icons.svg#{name}"/></svg>'


def clean(v):
    v = re.sub(r"\s*\(.*?\)", "", v)
    return (v.replace(" бензин", "").replace("Автомат 8-ст.", "АКПП-8").replace("4×4 полный", "4×4")
             .replace("6-ст. МКПП", "МКПП-6").replace("5-ст. МКПП", "МКПП-5"))


def load_models():
    out = []
    for m in json.loads((ROOT / "tools" / "models.json").read_text(encoding="utf-8")):
        s = dict(m["specs"])
        third = (("мест", s["Количество мест"]) if "Количество мест" in s else
                 ("грузоподъёмность", s["Грузоподъёмность"]) if "Грузоподъёмность" in s else
                 ("привод", s["Привод"]) if "Привод" in s else
                 ("коробка", s["Коробка передач"]) if "Коробка передач" in s else ("", ""))
        out.append({
            "slug": m["slug"], "name": m["name"], "short": m["name"].replace("JAC ", ""),
            "tag": m["tag"], "cat": m["category"],
            "price": "Цена по запросу" if m.get("hide_price") else m["price"],
            "price_num": 0 if m.get("hide_price") else int(re.sub(r"\D", "", m["price"])),
            "power": clean(s.get("Мощность", s.get("Мощность электромотора", ""))), "engine": clean(s.get("Двигатель", "")).replace(" + электромотор", " + электро"),
            "badge": m.get("badge", ""),
            "third": (third[0], clean(third[1])),
            "url": f"/models/{m['slug']}/", "img": f"/images/cars/{m['slug']}.webp",
            "card": f"/images/cars/{m['slug']}-card.webp",
        })
    return out


def low_price(ms):
    return min(m["price_num"] for m in ms if m["price_num"]) // 1_000_000 * 1_000_000


def money(n):
    return f"{n:,}".replace(",", " ")


# ---------------------------------------------------------------- общие куски

def head(n, title_extra=""):
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="robots" content="noindex, nofollow">
<title>Вариант {n} — JAC MOTORS ANGREN{title_extra}</title>
<link rel="canonical" href="https://jac-motors.uz/">
<link rel="icon" href="/jac-motors-logo.png" sizes="32x32">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{FONTS[n]}&display=swap" rel="stylesheet">
<script>if(!matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("rd-motion")</script>
<link rel="stylesheet" href="/css/rd-base.css?v=2">
<link rel="stylesheet" href="/css/rd{n}.css?v=3">
</head>
<body class="v{n}">
<a class="rd-skip" href="#models">Перейти к моделям</a>
"""


def header(logo_white=False):
    return f"""<header class="rd-header"><div class="rd-wrap rd-header-in">
<a href="/" class="rd-logo" aria-label="JAC MOTORS ANGREN — главная"><img src="/logo-nav.webp" alt="JAC" width="68" height="32"><span>Ангрен</span></a>
<nav class="rd-menu" aria-label="Разделы"><a href="#models">Модели</a><a href="#buy">Покупка</a><a href="#service">Сервис</a><a href="#contact">Контакты</a><a href="/uz/" lang="uz" class="rd-lang">UZ</a></nav>
<a class="rd-phone" href="{PHONE_HREF}">{icon("phone-alt")}<span>{PHONE}</span></a>
<button class="rd-burger" type="button" data-menu-toggle aria-expanded="false" aria-label="Меню"><i></i></button>
</div></header>
"""


def filters(target):
    btns = '<button type="button" data-filter="all" aria-pressed="true">Все</button>' + "".join(
        f'<button type="button" data-filter="{k}" aria-pressed="false">{v}</button>' for k, v in CATS)
    return f'<div class="rd-filters" data-filter-group="{target}" role="group" aria-label="Тип кузова">{btns}</div>'


def form(ms, title="Заявка на тест-драйв или кредит"):
    opts = "".join(f"<option>{e(m['name'])}</option>" for m in ms)
    return f"""<form class="rd-form" id="contactForm" novalidate>
<h3>{title}</h3>
<p class="rd-form-note">Перезвоним, ответим на вопросы и подберём удобное время.</p>
<label class="rd-field"><span>Имя</span><input name="name" autocomplete="name" required></label>
<label class="rd-field"><span>Телефон</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder="+998" required></label>
<label class="rd-field"><span>Модель</span><select name="model"><option value="">Пока не выбрал</option>{opts}</select></label>
<label class="rd-field"><span>Комментарий</span><textarea name="comment" rows="2" placeholder="Например: интересует кредит"></textarea></label>
<label class="rd-consent"><input type="checkbox" name="consent" required><span>Согласен на обработку персональных данных по <a href="/privacy.html" target="_blank" rel="noopener">политике конфиденциальности</a></span></label>
<button type="submit" class="rd-btn rd-btn-main">Отправить заявку</button>
<p class="rd-form-status" role="status" aria-live="polite"></p>
</form>"""


def contacts_list():
    return f"""<ul class="rd-contacts">
<li><span>Телефон</span><a href="{PHONE_HREF}">{PHONE}</a></li>
<li><span>Адрес</span>Ташкентская обл., г. Ангрен, ул. Охангарон, 107</li>
<li><span>Режим работы</span>Пн–Пт 8:30–20:00<br>Сб–Вс 9:00–17:00</li>
<li><span>Соцсети</span><a href="https://t.me/JacMotors_Angren" target="_blank" rel="noopener">Telegram</a> · <a href="https://www.instagram.com/jacmotors_angren/" target="_blank" rel="noopener">Instagram</a></li>
</ul>"""


def ymap():
    return (f'<div class="rd-map"><iframe title="JAC Ангрен на Яндекс Картах" src="{YMAP}" loading="lazy" allowfullscreen></iframe>'
            f'<a class="rd-btn rd-btn-line" href="{YMAP_LINK}" target="_blank" rel="noopener">Построить маршрут в Яндекс Картах</a></div>')


def footer(ms):
    links = "".join(f'<li><a href="{m["url"]}">{e(m["name"])}</a></li>' for m in ms)
    return f"""<footer class="rd-footer"><div class="rd-wrap">
<div class="rd-footer-grid">
<div><img src="/logo-nav.webp" alt="JAC" width="68" height="32" class="rd-footer-logo"><p>Официальный дилер JAC в Ангрене. Продажа, тест-драйв, кредит, сервис.</p><p><a href="{PHONE_HREF}">{PHONE}</a></p></div>
<div><h4>Модели</h4><ul class="rd-footer-models">{links}</ul></div>
<div><h4>Адрес</h4><p>Ташкентская обл., г. Ангрен,<br>ул. Охангарон, 107</p><p><a href="{YMAP_LINK}" target="_blank" rel="noopener">Открыть в Яндекс Картах</a></p></div>
</div>
<p class="rd-copy">© 2026 JAC MOTORS ANGREN · <a href="/privacy.html">Политика конфиденциальности</a></p>
</div></footer>
<script src="/js/rd-common.js?v=2"></script>
"""


def badge(m):
    return f' <em class="rd-badge">{e(m["badge"])}</em>' if m.get("badge") else ""


def seats(n):
    n = int(re.sub(r"\D", "", n) or 0)
    return f"{n} места" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else f"{n} мест"


def spec_line(m):
    parts = [m["power"], m["engine"]]
    if m["third"][1]:
        parts.append(seats(m["third"][1]) if m["third"][0] == "мест" else m["third"][1])
    return " · ".join(p for p in parts if p)


BENEFITS = [
    ("Официальный дилер", "Машины напрямую от JAC с заводской гарантией и документами."),
    ("Свой сервис", "Плановое ТО, ремонт и оригинальные запчасти — здесь же, в Ангрене."),
    ("Кредит и рассрочка", "Поможем подобрать программу банка и собрать документы."),
    ("Тест-драйв", "Сядьте за руль перед покупкой — запишем на удобное время."),
]
STEPS = [
    ("Выберите модель", "Посмотрите каталог или позвоните — подскажем, что подойдёт под ваши задачи."),
    ("Тест-драйв", "Приезжайте в салон на Охангарон, 107 и проедьтесь на машине."),
    ("Оформление", "Наличные, кредит или рассрочка — подготовим документы."),
    ("Ключи", "Забираете машину, а на ТО возвращаетесь к нам же."),
]


# ---------------------------------------------------------------- Вариант 1 «Графит»

def v1(ms):
    low = low_price(ms)
    hero_m = next(m for m in ms if m["slug"] == "js8")
    marquee = "".join(f"<span>{e(m['short'])}</span>" for m in ms)
    rows = "".join(f"""<li class="v1-row" data-cat="{m['cat']}"><a href="{m['url']}">
<span class="v1-row-cat">{CAT_ONE[m['cat']]}</span>
<span class="v1-row-name">{e(m['short'])}{badge(m)}</span>
<span class="v1-row-spec">{e(spec_line(m))}</span>
<span class="v1-row-price">{e(m['price'])}</span>
<span class="v1-row-img"><img src="{m['card']}" alt="{e(m['name'])}" width="640" height="400" loading="lazy"></span>
</a></li>""" for m in ms)
    benefits = "".join(f'<li data-reveal style="--d:{i}"><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(BENEFITS))
    steps = "".join(f'<li data-reveal style="--d:{i}"><b>{i + 1}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(STEPS))
    return head(1) + header() + f"""<main>
<section class="v1-hero" id="top">
<div class="rd-wrap v1-hero-grid">
<div class="v1-hero-text">
<p class="v1-kicker" data-reveal>Официальный дилер JAC · Ангрен</p>
<h1 class="v1-h1" data-split="chars">Ваш JAC ждёт вас в Ангрене</h1>
<p class="v1-lead" data-reveal style="--d:6">{len(ms)} моделей — от городского кроссовера до грузовика для бизнеса. Цены от <b><span data-count="{low}">{money(low)}</span> сум</b>.</p>
<div class="v1-ctas" data-reveal style="--d:8"><a class="rd-btn rd-btn-main" href="#models">Смотреть модели</a><a class="rd-btn rd-btn-line" href="{PHONE_HREF}">{icon("phone-alt")} {PHONE}</a></div>
</div>
<a class="v1-plinth" href="{hero_m['url']}" data-reveal style="--d:3">
<img src="{hero_m['img']}" alt="JAC JS8 — кроссовер на 7 мест" width="1000" height="590" fetchpriority="high">
<span class="v1-plinth-cap"><b>JAC JS8</b><span>кроссовер, 7 мест</span><em>{e(hero_m['price'])}</em></span>
</a>
</div>
<div class="v1-marquee" aria-hidden="true"><div>{marquee}{marquee}</div></div>
</section>

<section class="v1-models" id="models"><div class="rd-wrap">
<div class="v1-head"><h2 data-split="words">Модельный ряд</h2>{filters("#v1list")}</div>
<ul class="v1-list" id="v1list">{rows}</ul>
<div class="v1-cursor-img" aria-hidden="true"><img alt=""></div>
</div></section>

<section class="v1-benefits" id="service"><div class="rd-wrap">
<h2 data-split="words">Почему покупают у нас</h2>
<ul class="v1-ben">{benefits}</ul>
</div></section>

<section class="v1-steps" id="buy"><div class="rd-wrap">
<h2 data-split="words">Как купить JAC</h2>
<ol class="v1-steplist">{steps}</ol>
</div></section>

<section class="v1-contact" id="contact"><div class="rd-wrap v1-contact-grid">
<div><h2 data-split="words">Приезжайте на тест-драйв</h2>{contacts_list()}{ymap()}</div>
<div data-reveal>{form(ms)}</div>
</div></section>
</main>
""" + footer(ms) + '<script src="/js/rd1.js?v=2"></script>\n</body></html>\n'


# ---------------------------------------------------------------- Вариант 2 «Ангрен»

TOPO = "".join(
    f'<path d="M-50 {120 + i * 42} C 200 {60 + i * 40}, 420 {200 + i * 38}, 720 {110 + i * 44} S 1200 {40 + i * 46}, 1500 {150 + i * 40}" />'
    for i in range(11))


def v2(ms):
    low = low_price(ms)
    by = {m["slug"]: m for m in ms}
    purposes = [
        ("Для бизнеса", "Бортовой, тентованный или промтоварный X200 и фургоны — работают каждый день.", "x200t", "commercial"),
        ("Для семьи", "JS8 на 7 мест и минивэны на 9 мест — места хватит всем.", "js8", "crossovers"),
        ("Для дороги в горы", "Пикапы T8 и T9 с турбомотором — на Камчик и за город.", "t9", "pickups"),
    ]
    tiles = "".join(f"""<a class="v2-tile" href="#models" data-jump="{cat}" data-reveal style="--d:{i}">
<img src="{by[slug]['img']}" alt="{e(by[slug]['name'])}" loading="lazy">
<h3>{t}</h3><p>{d}</p><span class="v2-tile-go">Смотреть {icon("arrow-right")}</span></a>""" for i, (t, d, slug, cat) in enumerate(purposes))
    cards = "".join(f"""<article class="v2-card" data-cat="{m['cat']}">
<a href="{m['url']}" class="v2-card-img"><img src="{m['card']}" alt="{e(m['name'])}" width="640" height="400" loading="lazy"></a>
<div class="v2-card-body"><span class="v2-card-cat">{e(m['tag'])}</span><h3><a href="{m['url']}">{e(m['name'])}</a>{badge(m)}</h3>
<p class="v2-card-spec">{e(spec_line(m))}</p>
<div class="v2-card-foot"><b>{e(m['price'])}</b><a href="#contact" class="v2-card-btn" data-pick-model="{e(m['name'])}">Тест-драйв</a></div></div>
</article>""" for m in ms)
    benefits = "".join(f'<li data-reveal style="--d:{i}"><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(BENEFITS))
    steps = "".join(f'<li data-reveal style="--d:{i}"><b>{i + 1}</b><div><h3>{t}</h3><p>{d}</p></div></li>' for i, (t, d) in enumerate(STEPS))
    return head(2) + header() + f"""<main>
<section class="v2-hero" id="top">
<svg class="v2-topo" viewBox="0 0 1440 600" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{TOPO}</svg>
<div class="rd-wrap v2-hero-in">
<p class="v2-kicker" data-reveal>JAC MOTORS · Ангрен, ул. Охангарон, 107</p>
<h1 class="v2-h1" data-split="words">Машина под вашу дорогу — от Ангрена до Камчика</h1>
<p class="v2-lead" data-reveal style="--d:4">Официальный дилер JAC: {len(ms)} моделей от <b><span data-count="{low}">{money(low)}</span> сум</b>, кредит и рассрочка, свой сервис.</p>
<div class="v2-ctas" data-reveal style="--d:6"><a class="rd-btn rd-btn-main" href="#models">Подобрать машину</a><a class="rd-btn rd-btn-line" href="{PHONE_HREF}">{icon("phone-alt")} {PHONE}</a></div>
</div>
<div class="v2-hero-car" data-reveal style="--d:3"><img src="{by['t9']['img']}" alt="Пикап JAC T9" width="1000" height="666" fetchpriority="high"></div>
</section>

<section class="v2-purpose"><div class="rd-wrap">
<h2 data-split="words">Для чего вам машина?</h2>
<div class="v2-tiles">{tiles}</div>
</div></section>

<section class="v2-models" id="models"><div class="rd-wrap">
<div class="v2-models-head"><h2 data-split="words">Все модели и цены</h2>{filters("#v2grid")}</div>
<div class="v2-grid" id="v2grid">{cards}</div>
</div></section>

<section class="v2-band" id="service"><div class="rd-wrap">
<h2 data-split="words">Покупка без лишних хлопот</h2>
<ul class="v2-ben">{benefits}</ul>
</div></section>

<section class="v2-steps" id="buy"><div class="rd-wrap v2-steps-grid">
<h2 data-split="words">Четыре шага до ключей</h2>
<ol class="v2-steplist"><i class="v2-steps-line" aria-hidden="true"></i>{steps}</ol>
</div></section>

<section class="v2-contact" id="contact"><div class="rd-wrap v2-contact-grid">
<div data-reveal>{form(ms)}</div>
<div><h2 data-split="words">Ждём в салоне</h2>{contacts_list()}{ymap()}</div>
</div></section>
</main>
""" + footer(ms) + '<script src="/js/rd2.js?v=2"></script>\n</body></html>\n'


# ---------------------------------------------------------------- Вариант 3 «Индустриал»

def v3(ms):
    low = low_price(ms)
    by = {m["slug"]: m for m in ms}
    featured = [by[s] for s in ("x200b", "js6", "js8", "t9", "t8", "rf8", "m4")]
    code = lambda m: m["short"].split()[0]
    track = "".join(f"""<article class="v3-slide">
<span class="v3-slide-code" aria-hidden="true">{code(m)}</span>
<img src="{m['img']}" alt="{e(m['name'])}" loading="lazy">
<div class="v3-slide-info"><h3>{e(m['name'])}</h3><p>{e(m['tag'])}</p>
<dl><div><dt>Мощность</dt><dd>{e(m['power'])}</dd></div><div><dt>Двигатель</dt><dd>{e(m['engine'])}</dd></div><div><dt>{e(m['third'][0].capitalize())}</dt><dd>{e(m['third'][1])}</dd></div></dl>
<div class="v3-slide-foot"><b>{e(m['price'])}</b><a href="{m['url']}">Подробнее {icon("arrow-right")}</a></div></div>
</article>""" for m in featured)
    table = "".join(f"""<a class="v3-cell" data-cat="{m['cat']}" href="{m['url']}">
<img src="{m['card']}" alt="" width="640" height="400" loading="lazy">
<span class="v3-cell-cat">{CAT_ONE[m['cat']]}</span><h3>{e(m['name'])}{badge(m)}</h3><span class="v3-cell-spec">{e(spec_line(m))}</span><b>{e(m['price'])}</b></a>""" for m in ms)
    benefits = "".join(f'<li data-reveal style="--d:{i}"><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(BENEFITS))
    steps = "".join(f'<li data-reveal style="--d:{i}"><b>{i + 1}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(STEPS))
    return head(3) + header() + f"""<main>
<section class="v3-hero" id="top">
<div class="rd-wrap">
<p class="v3-kicker" data-reveal>Официальный дилер · Ангрен</p>
<h1 class="v3-h1"><span class="v3-h1-line" data-split="chars">JAC</span><span class="v3-h1-line v3-h1-red" data-split="chars">работает.</span></h1>
<div class="v3-hero-row">
<p class="v3-lead" data-reveal style="--d:5">Грузовики, пикапы, кроссоверы и минивэны — {len(ms)} моделей в одном салоне. От <b><span data-count="{low}">{money(low)}</span> сум</b>, кредит и рассрочка.</p>
<div class="v3-ctas" data-reveal style="--d:6"><a class="rd-btn rd-btn-main" href="#models">Каталог</a><a class="rd-btn rd-btn-line" href="{PHONE_HREF}">{icon("phone-alt")} {PHONE}</a></div>
</div>
</div>
<div class="v3-hero-car" data-reveal style="--d:2"><img src="{by['x200b']['img']}" alt="Грузовик JAC X200" fetchpriority="high"></div>
<div class="v3-ticker" aria-hidden="true"><div>{"".join(f"<span>{e(m['short'])} — {e(m['price'])}</span>" for m in ms) * 2}</div></div>
</section>

<section class="v3-pin" aria-label="Популярные модели">
<div class="v3-pin-sticky">
<div class="rd-wrap v3-pin-head"><h2 data-split="words">Хиты салона</h2><span class="v3-pin-count"><b>01</b> / {len(featured):02d}</span></div>
<div class="v3-track">{track}</div>
<div class="v3-progress" aria-hidden="true"><i></i></div>
</div>
</section>

<section class="v3-models" id="models"><div class="rd-wrap">
<div class="v3-models-head"><h2 data-split="words">Весь модельный ряд</h2>{filters("#v3table")}</div>
<div class="v3-table" id="v3table">{table}</div>
</div></section>

<section class="v3-ben" id="service"><div class="rd-wrap">
<h2 data-split="words">Покупаете у официального дилера</h2>
<ul>{benefits}</ul>
</div></section>

<section class="v3-steps" id="buy"><div class="rd-wrap">
<h2 data-split="words">Как купить</h2>
<ol>{steps}</ol>
</div></section>

<section class="v3-contact" id="contact"><div class="rd-wrap v3-contact-grid">
<div><h2 data-split="words">Записаться на тест-драйв</h2>{contacts_list()}{ymap()}</div>
<div data-reveal>{form(ms, "Оставьте номер — перезвоним")}</div>
</div></section>
</main>
""" + footer(ms) + '<script src="/js/rd3.js?v=2"></script>\n</body></html>\n'


# ---------------------------------------------------------------- Вариант 4 «Витрина»

def v4(ms):
    import build_preview
    hero = build_preview.hero_b(build_preview.models())
    aisles = ""
    for i, (cat, label) in enumerate(CATS):
        group = [m for m in ms if m["cat"] == cat]
        if not group:
            continue
        cards = "".join(f"""<a class="v4-card" href="{m['url']}">
<span class="v4-card-img"><img src="{m['card']}" alt="{e(m['name'])}" width="640" height="400" loading="lazy"></span>
<span class="v4-card-name">{e(m['name'])}{badge(m)}</span><span class="v4-card-spec">{e(spec_line(m))}</span>
<span class="v4-card-price">{e(m['price'])}</span></a>""" for m in group)
        aisles += f"""<div class="v4-aisle" data-reveal>
<div class="v4-aisle-head"><h3>{label}</h3><span>{len(group)} {"модель" if len(group) == 1 else "модели" if len(group) < 5 else "моделей"}</span>
<div class="v4-arrows"><button type="button" class="v4-arrow" data-dir="-1" aria-label="Назад">{icon("arrow-right")}</button><button type="button" class="v4-arrow" data-dir="1" aria-label="Вперёд">{icon("arrow-right")}</button></div></div>
<div class="v4-row">{cards}</div></div>"""
    benefits = "".join(f'<li data-reveal style="--d:{i}"><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(BENEFITS))
    steps = "".join(f'<li data-reveal style="--d:{i}"><b>{i + 1}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(STEPS))
    return (head(4).replace('<link rel="stylesheet" href="/css/rd-base.css?v=2">',
                            '<link rel="stylesheet" href="/css/hero-variants.css?v=20261210">\n<link rel="stylesheet" href="/css/rd-base.css?v=2">')
            + header() + f"""<main>
{hero}

<section class="v4-cat" id="models"><div class="rd-wrap">
<div class="v4-cat-head"><h2 data-split="words">Модельный ряд по типам</h2><p data-reveal>Листайте ряды вбок — как будто идёте по салону.</p></div>
{aisles}
</div></section>

<section class="v4-credit" id="buy"><div class="rd-wrap v4-credit-in" data-reveal>
<div><h2>Кредит и рассрочка</h2><p>Подберём программу банка под ваш бюджет и поможем собрать документы. Звоните или оставьте заявку — расскажем условия на сегодня.</p></div>
<div class="v4-credit-btns"><a class="rd-btn rd-btn-main" href="#contact">Узнать условия</a><a class="rd-btn rd-btn-line" href="{PHONE_HREF}">{icon("phone-alt")} {PHONE}</a></div>
</div></section>

<section class="v4-ben" id="service"><div class="rd-wrap">
<h2 data-split="words">Почему у нас</h2>
<ul class="v4-benlist">{benefits}</ul>
<h2 class="v4-steps-title" data-split="words">Как купить</h2>
<ol class="v4-steplist">{steps}</ol>
</div></section>

<section class="v4-contact" id="contact"><div class="rd-wrap v4-contact-grid">
<div><h2 data-split="words">Приезжайте в салон</h2>{contacts_list()}{ymap()}</div>
<div data-reveal>{form(ms)}</div>
</div></section>
</main>
""" + footer(ms) + '<script src="/js/hero-variants.js?v=20261210"></script><script src="/js/rd4.js?v=2"></script>\n</body></html>\n')


def main():
    ms = load_models()
    for n, fn in ((1, v1), (2, v2), (3, v3), (4, v4)):
        out = ROOT / "preview" / str(n) / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(fn(ms), encoding="utf-8")
    print("готово: preview/1/ … preview/4/")


if __name__ == "__main__":
    main()
