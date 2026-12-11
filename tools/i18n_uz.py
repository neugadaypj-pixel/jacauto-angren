"""Тексты интерфейса на русском и узбекском (латиница) и перевод главной страницы.

Узбекская латиница: oʻ, gʻ пишутся с U+02BB (ʻ), тутуқ белгиси — U+02BC (ʼ).
Если на русской главной (index.html) меняется текст, добавьте перевод сюда:
сборка остановится и покажет строку, которая осталась без перевода.
"""

import re

UI = {
    "ru": {
        "lang_label": "RU", "og_locale": "ru_RU", "menu": "Меню",
        "nav_home": "Главная", "nav_models": "Модели", "nav_about": "О нас",
        "nav_services": "Сервис", "nav_contact": "Контакты", "crumbs": "Навигация",
        "address": "Ташкентская область, г. Ангрен, ул. Охангарон, 107",
        "footer_about": "Официальный дилер JAC в Узбекистане. Салон и сервис в Ангрене.",
        "privacy": "Политика конфиденциальности",
        "privacy_desc": "Как сайт JAC MOTORS ANGREN обрабатывает персональные данные из заявок.",
        "consent_html": 'Я согласен на обработку персональных данных согласно '
                        '<a href="{url}" target="_blank" rel="noopener">политике конфиденциальности</a>',
        "model_title": "{name} в Ангрене — цена {price}, характеристики | JAC MOTORS ANGREN",
        "model_desc": "{name} ({tag}) у официального дилера JAC в Ангрене: цена {price}, "
                      "характеристики, кредит и тест-драйв. Звоните: {phone}.",
        "img_alt": "{name} — {tag}, фото",
        "call": "Позвонить", "test_drive_btn": "Заявка на тест-драйв",
        "specs_title": "Описание и характеристики {name}", "lead_title": "Заявка на {name}",
        "ph_name": "Ваше имя", "ph_phone": "Номер телефона", "ph_comment_opt": "Комментарий (необязательно)",
        "send_lead": "Отправить заявку", "other_models": "Другие модели", "more": "Подробнее",
    },
    "uz": {
        "lang_label": "UZ", "og_locale": "uz_UZ", "menu": "Menyu",
        "nav_home": "Bosh sahifa", "nav_models": "Modellar", "nav_about": "Biz haqimizda",
        "nav_services": "Servis", "nav_contact": "Kontaktlar", "crumbs": "Navigatsiya",
        "address": "Toshkent viloyati, Angren shahri, Ohangaron koʻchasi, 107",
        "footer_about": "Oʻzbekistondagi JAC rasmiy dileri. Angrendagi salon va servis.",
        "privacy": "Maxfiylik siyosati",
        "privacy_desc": "JAC MOTORS ANGREN sayti arizalardagi shaxsiy maʼlumotlarni qanday qayta ishlaydi.",
        "consent_html": 'Shaxsiy maʼlumotlarimni <a href="{url}" target="_blank" rel="noopener">maxfiylik '
                        'siyosatiga</a> muvofiq qayta ishlashga roziman',
        "model_title": "{name} Angrenda — narxi {price}, xususiyatlari | JAC MOTORS ANGREN",
        "model_desc": "{name} ({tag}) Angrendagi JAC rasmiy dilerida: narxi {price}, xususiyatlari, "
                      "kredit va test-drayv. Qoʻngʻiroq qiling: {phone}.",
        "img_alt": "{name} — {tag}, surat",
        "call": "Qoʻngʻiroq qilish", "test_drive_btn": "Test-drayvga yozilish",
        "specs_title": "{name}: tavsif va xususiyatlar", "lead_title": "{name} uchun ariza",
        "ph_name": "Ismingiz", "ph_phone": "Telefon raqamingiz", "ph_comment_opt": "Izoh (ixtiyoriy)",
        "send_lead": "Ariza yuborish", "other_models": "Boshqa modellar", "more": "Batafsil",
    },
}

MODEL_NAMES_UZ = {
    "x200b": "JAC X200 Bortli",
    "x200t": "JAC X200 Tentli",
    "x200p": "JAC X200 Promtovar",
}

# Целые текстовые узлы главной: <tag> Текст </tag>
TEXT = {
    "Главная": "Bosh sahifa", "Модели": "Modellar", "О нас": "Biz haqimizda", "Сервис": "Servis",
    "Контакты": "Kontaktlar",
    "Официальный дилер JAC в Ангрене": "Angrendagi rasmiy JAC dileri",
    "Автомобили JAC в Ангрене": "JAC avtomobillari Angrenda",
    "14 моделей: седаны, кроссоверы, пикапы, минивэны и коммерческий транспорт. Кредит и рассрочка, "
    "тест-драйв, заводская гарантия и сервис.":
        "14 ta model: sedanlar, krossoverlar, pikaplar, minivenlar va tijorat transporti. Kredit va "
        "muddatli toʻlov, test-drayv, zavod kafolati va servis.",
    "Смотреть модели": "Modellarni koʻrish",
    "JAC JS8 · кроссовер, 7 мест": "JAC JS8 · krossover, 7 oʻrin",
    "313 950 000 сум": "313 950 000 soʻm",
    "Модельный ряд": "Model qatori",
    "Автомобили JAC в Узбекистане": "Oʻzbekistonda JAC avtomobillari",
    "От городских кроссоверов до коммерческого транспорта": "Shahar krossoverlaridan tijorat transportigacha",
    "Все модели": "Barcha modellar", "Кроссоверы": "Krossoverlar", "Седаны": "Sedanlar",
    "Пикапы": "Pikaplar", "Минивэны": "Minivenlar", "Коммерческие": "Tijorat", "Типы автомобилей": "Avtomobil turlari",
    "Не нашли нужную модель? Свяжитесь с нами.": "Kerakli modelni topmadingizmi? Biz bilan bogʻlaning.",
    "Подобрать авто": "Avto tanlash",
    "Официальный дилер": "Rasmiy diler",
    "Прямые поставки с заводской гарантией": "Zavod kafolati bilan toʻgʻridan-toʻgʻri yetkazib berish",
    "Сервисный центр": "Servis markazi",
    "Оригинальные запчасти и квалифицированное ТО": "Original ehtiyot qismlar va malakali texnik xizmat",
    "Кредит и лизинг": "Kredit va lizing",
    "Подберём удобные условия оплаты": "Qulay toʻlov shartlarini tanlab beramiz",
    "О компании": "Kompaniya haqida",
    "Мы — официальный дилер JAC в Узбекистане. Современные, надёжные и технологичные автомобили для "
    "города, семьи и бизнеса.":
        "Biz — Oʻzbekistondagi JAC rasmiy dileri. Shahar, oila va biznes uchun zamonaviy, ishonchli va "
        "texnologik avtomobillar.",
    "Автомобили напрямую от производителя": "Avtomobillar toʻgʻridan-toʻgʻri ishlab chiqaruvchidan",
    "Заводская гарантия и обслуживание": "Zavod kafolati va xizmat koʻrsatish",
    "Кредит, лизинг, рассрочка": "Kredit, lizing, muddatli toʻlov",
    "Тест-драйв перед покупкой": "Xariddan oldin test-drayv",
    "Связаться": "Bogʻlanish",
    "Наши услуги": "Xizmatlarimiz",
    "Полный спектр услуг": "Toʻliq xizmatlar majmuasi",
    "От выбора автомобиля до его обслуживания — мы рядом":
        "Avtomobil tanlashdan unga xizmat koʻrsatishgacha — biz yoningizdamiz",
    "Продажа": "Sotuv",
    "Весь модельный ряд JAC с заводской гарантией.": "JAC ning butun model qatori zavod kafolati bilan.",
    "Тест-драйв": "Test-drayv",
    "Испытайте автомобиль в реальных условиях.": "Avtomobilni real sharoitda sinab koʻring.",
    "Оригинальные запчасти и профессиональное ТО.": "Original ehtiyot qismlar va professional texnik xizmat.",
    "Гарантия": "Kafolat",
    "Гарантийное и постгарантийное обслуживание.": "Kafolatli va kafolatdan keyingi xizmat.",
    "Кредит": "Kredit",
    "Подобрать модель": "Model tanlash", "Записаться на тест-драйв": "Test-drayvga yozilish",
    "Записаться на ТО": "Texnik xizmatga yozilish", "Задать вопрос": "Savol berish", "Узнать условия": "Shartlarni bilish",
    "Выгодные программы. Оформление за 1 день.": "Qulay dasturlar. 1 kunda rasmiylashtirish.",
    "Готовы выбрать JAC?": "JAC tanlashga tayyormisiz?",
    "Запишитесь на тест-драйв или получите консультацию": "Test-drayvga yoziling yoki maslahat oling",
    "Позвонить": "Qoʻngʻiroq qilish",
    "Заявка": "Ariza",
    "Свяжитесь с JAC MOTORS ANGREN": "JAC MOTORS ANGREN bilan bogʻlaning",
    "Мы всегда на связи и готовы помочь.": "Biz doim aloqadamiz va yordamga tayyormiz.",
    "Телефон": "Telefon", "Адрес": "Manzil",
    "Ташкентская область, г. Ангрен, ул. Охангарон, 107": UI["uz"]["address"],
    "Режим работы": "Ish vaqti",
    "Пн-Пт: 8:30 – 20:00": "Du–Ju: 8:30 – 20:00",
    "Сб-Вс: 9:00 – 17:00": "Sh–Ya: 9:00 – 17:00",
    "Оставить заявку": "Ariza qoldirish",
    "Мы перезвоним в течение 15 минут": "15 daqiqa ichida qayta qoʻngʻiroq qilamiz",
    "Выберите модель": "Modelni tanlang",
    "Отправить": "Yuborish",
    "Построить маршрут": "Yoʻnalish qurish",
    "Официальный дилер JAC в Узбекистане.": "Oʻzbekistondagi JAC rasmiy dileri.",
    "Навигация": "Navigatsiya",
    "Политика конфиденциальности": "Maxfiylik siyosati",
    "Автомобили JAC в Ангрене — каталог и сервис | JAC MOTORS ANGREN":
        "JAC avtomobillari Angrenda — katalog va servis | JAC MOTORS ANGREN",
}

# Значения атрибутов (content, alt, placeholder, aria-label, title)
ATTR = {
    "Хочу записаться на тест-драйв": "Test-drayvga yozilmoqchiman",
    "Хочу записаться на техобслуживание": "Texnik xizmatga yozilmoqchiman",
    "Вопрос по гарантии": "Kafolat boʻyicha savol",
    "Хочу узнать условия кредита": "Kredit shartlarini bilmoqchiman",
    "Официальный дилер JAC в Ангрене: 14 моделей от 209 000 000 сум — седаны, кроссоверы, пикапы, "
    "минивэны и коммерческий транспорт. Кредит, тест-драйв, сервис. Тел. 71 200 77 11.":
        "Angrendagi JAC rasmiy dileri: 209 000 000 soʻmdan boshlab 14 ta model — sedanlar, krossoverlar, "
        "pikaplar, minivenlar va tijorat transporti. Kredit, test-drayv, servis. Tel. 71 200 77 11.",
    "Автомобили JAC в Ангрене — JAC MOTORS ANGREN": "JAC avtomobillari Angrenda — JAC MOTORS ANGREN",
    "Каталог автомобилей JAC, цены, тест-драйв и сервис в Ангрене. Свяжитесь с нами для консультации.":
        "JAC avtomobillari katalogi, narxlar, test-drayv va servis Angrenda. Maslahat uchun biz bilan bogʻlaning.",
    "Каталог автомобилей JAC, цены, тест-драйв и сервис в Ангрене.":
        "JAC avtomobillari katalogi, narxlar, test-drayv va servis Angrenda.",
    "Меню": "Menyu",
    "Кроссовер JAC JS8 — 7 мест, 1.5 Turbo 180 л.с.": "JAC JS8 krossoveri — 7 oʻrin, 1.5 Turbo 180 o.k.",
    "Предыдущий": "Oldingi", "Следующий": "Keyingi",
    "Ваше имя": "Ismingiz", "Номер телефона": "Telefon raqamingiz",
    "Модель автомобиля": "Avtomobil modeli", "Комментарий": "Izoh",
    "JAC MOTORS ANGREN на карте": "JAC MOTORS ANGREN xaritada",
}

# Куски со вложенной разметкой
RAW = [
    ('<span class="hero-sub">от <em>209 000 000 сум</em></span>',
     '<span class="hero-sub"><em>209 000 000 soʻm</em>dan boshlab</span>'),
    (UI["ru"]["consent_html"].format(url="/privacy.html"), UI["uz"]["consent_html"].format(url="/privacy.html")),
    ("JAC MOTORS ANGREN. Все права защищены. ·", "JAC MOTORS ANGREN. Barcha huquqlar himoyalangan. ·"),
    # узбекская страница написана латиницей — заранее грузим латинские шрифты
    ('href="/fonts/nunito-cyrillic.woff2"', 'href="/fonts/nunito-latin.woff2"'),
    ('href="/fonts/rubik-cyrillic.woff2"', 'href="/fonts/rubik-latin.woff2"'),
]


def translate_html(text):
    for ru, uz in RAW:
        if ru not in text:
            raise SystemExit(f"перевод: в index.html нет «{ru[:70]}» — обновите tools/i18n_uz.py")
        text = text.replace(ru, uz)
    for ru, uz in TEXT.items():
        text = re.sub(r">(\s*)" + re.escape(ru) + r"(\s*)<", lambda m: f">{m.group(1)}{uz}{m.group(2)}<", text)
    for ru, uz in ATTR.items():
        text = text.replace(f'="{ru}"', f'="{uz}"')
    return text


PRIVACY_UZ = """
    <h1>Maxfiylik siyosati</h1>
    <p>Ushbu siyosat JAC MOTORS ANGREN avtosalonining jac-motors.uz sayti (keyingi oʻrinlarda —
    «Sayt», «biz») qanday shaxsiy maʼlumotlarni yigʻishi va ulardan qanday foydalanishini tavsiflaydi.
    Siyosat Oʻzbekiston Respublikasining «Shaxsga doir maʼlumotlar toʻgʻrisida»gi OʻRQ-547-son
    Qonuniga muvofiq tuzilgan.</p>

    <h2>1. Qanday maʼlumotlarni yigʻamiz</h2>
    <ul>
        <li>ism;</li>
        <li>telefon raqami;</li>
        <li>qiziqtirgan avtomobil modeli va izoh (agar koʻrsatgan boʻlsangiz).</li>
    </ul>
    <p>Maʼlumotlar faqat siz ariza shaklini oʻzingiz yuborganingizda uzatiladi.</p>

    <h2>2. Ulardan nima uchun foydalanamiz</h2>
    <p>Arizangiz boʻyicha siz bilan bogʻlanish uchun: maslahat berish, test-drayvga yozish,
    kredit yoki servis xizmatini hisoblash. Alohida roziligingizsiz reklama yubormaymiz va
    maʼlumotlarni uchinchi shaxslarga sotmaymiz.</p>

    <h2>3. Maʼlumotlar qanday saqlanadi</h2>
    <p>Ariza himoyalangan ulanish (HTTPS) orqali avtosalon menejerlarining ishchi Telegram-chatiga
    uzatiladi. Maʼlumotlar arizani koʻrib chiqish va qonun talablarini bajarish uchun zarur
    boʻlgan muddatdan ortiq saqlanmaydi.</p>

    <h2>4. Analitika</h2>
    <p>Sayt veb-analitika xizmatlaridan (Google Analytics, Yandex Metrika) foydalanishi mumkin.
    Ular tashriflar haqida shaxsni aniqlab boʻlmaydigan maʼlumotlarni yigʻadi: sahifalar,
    qurilma, oʻtish manbai.</p>

    <h2>5. Sizning huquqlaringiz</h2>
    <p>Istalgan vaqtda maʼlumotlaringizni soʻrashingiz, tuzatishingiz yoki oʻchirishingiz,
    shuningdek ularni qayta ishlashga roziligingizni qaytarib olishingiz mumkin:
    <a href="tel:{phone_href}">{phone}</a> raqamiga qoʻngʻiroq qiling yoki
    <a href="mailto:jacmotorsangren@gmail.com">jacmotorsangren@gmail.com</a> manziliga yozing.</p>

    <h2>6. Kontaktlar</h2>
    <p>JAC MOTORS ANGREN, {address}.</p>
"""
