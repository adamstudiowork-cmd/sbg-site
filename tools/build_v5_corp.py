#!/usr/bin/env python3
"""Превью корпоративных страниц v5 для согласования с клиентом (Figma: секция 1669:2646).
Страницы лежат отдельно в /v5/corp/ и не связаны с меню основного сайта; закрыты от индексации.
Запуск: python3 tools/build_v5_corp.py (после tools/build_v5_pages.py, если менялась главная)."""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(__file__))
import build_v5_pages as B
from v5_parts import *

HERE = os.path.dirname(__file__)
CORP_VER = "20261231-2"

# Иконки из набора Material Design Icons в Figma (1:18546): [x, y, path] в поле 24×24
_ic = json.load(open(os.path.join(HERE, "corp_icons.json"), encoding="utf-8"))
_extra = "".join(f'    <symbol id="i-{k}" viewBox="0 0 24 24"><path transform="translate({x} {y})" d="{d}"/></symbol>\n' for k, (x, y, d) in _ic.items())
B.SPRITE = B.SPRITE.replace("  </defs>", _extra + "  </defs>")

def ic(k):
    return f'<svg><use href="#i-{k}"/></svg>'

def btn_dl(t, href, kind="white", cls=""):
    """Кнопка как btn(), но со стрелкой-загрузкой."""
    return btn(t, href, kind, cls).replace('<use href="#i-ar"/>', '<use href="#i-download"/>')

# =================== О компании (корпоративная) ===================
def stats_block():
    stats = [("2018", "год основания, г. Ош"), ("23", "объекта сданы в эксплуатацию"), ("17+", "контрактов за 2025 год"),
             ("7 из 7", "областей Кыргызстана"), ("2 400", "м³/сут — мощность КОС в Узгене"), ("8", "направлений работы")]
    li = "".join(f'<li class="rv" style="--d:{i*.06:.2f}s"><b>{n}</b><span>{s}</span></li>' for i, (n, s) in enumerate(stats))
    return f'''<section class="panel sec">
  {kicker("SBG В ЦИФРАХ")}
  {h2("Компания", "в цифрах")}
  <ul class="cstats">{li}</ul>
</section>'''

def history_block():
    hist = [("2018", "Основание", "4 апреля в Оше зарегистрирована ОсОО «Ширин Бизнес Групп»."),
            ("2019", "Первые объекты", "Ресторан «Эльдорадо Гранд» в Оше."),
            ("2020", "Аэропорт и соцобъекты", "Капремонт автовокзала Ош, больница Кара-Суу, ирригация аэропорта Ош."),
            ("2021", "Алайский район", "Кровля АВК аэропорта Ош, детсад и футбольное поле в Алайском районе."),
            ("2022", "Вода и спорт", "Спорткомплекс Муркут, скважина Кок-Жар, центральный канал Бужум."),
            ("2023", "Проект АБР", "Капремонт ЛЭП Кызыл-Кыя и Баткен по проекту Азиатского банка развития, аэропорт Баткен."),
            ("2024–2025", "Очистные сооружения", "КОС в Узгене на 2 400 м³/сут, производственный цех 992 м² в Нарынской области.")]
    li = "".join(f'<li class="rv" style="--d:{i*.07:.2f}s"><em>{y}</em><i aria-hidden="true"><svg><use href="#hx"/></svg></i><b>{t}</b><span>{s}</span></li>' for i, (y, t, s) in enumerate(hist))
    return f'''<section class="panel sec">
  {kicker("ИСТОРИЯ")}
  {h2("Путь", "с 2018 года")}
  <ol class="chist">{li}</ol>
</section>'''

def leaders_block():
    ppl = [("Бектаева Ырыс Жамгырчыевна", "Генеральный директор", True), ("ФИО", "Должность", False), ("ФИО", "Должность", False), ("ФИО", "Должность", False)]
    li = "".join(f'<li class="rv{"" if real else " is-tbd"}" style="--d:{i*.08:.2f}s"><span class="clead__ph">{ic("account")}</span><b>{n}</b><span>{r}</span></li>' for i, (n, r, real) in enumerate(ppl))
    return f'''<section class="panel sec">
  {kicker("РУКОВОДСТВО")}
  {h2("Команда", "управления")}
  <ul class="clead">{li}</ul>
</section>'''

def about_corp(R, A):
    html = B.about(R, A)
    i = html.index('<section class="panel sec">')
    html = html[:i] + stats_block() + "\n\n" + html[i:]
    j = html.index('<div class="duo2 duo2--res">')
    html = html[:j] + history_block() + "\n\n" + leaders_block() + "\n\n" + html[j:]
    html = html.replace(btn("Запросить документы", R + "contacts/"), btn("Документы и сертификаты", R + "corp/documents/"))
    return html

# =================== Документы и качество ===================
def documents(R, A):
    rows = [("Полное наименование", "Общество с ограниченной ответственностью «Ширин Бизнес Групп»"), ("Краткое наименование", "ОсОО «Ширин Бизнес Групп» (SBG)"),
            ("Дата регистрации", "4 апреля 2018 года"), ("Фактический адрес", "Кыргызская Республика, г. Ош, ул. Узгенская, 48, 723510"),
            ("Руководитель", "Генеральный директор Бектаева Ырыс Жамгырчыевна"), ("ИНН / ОКПО", "00404201810056 / 29997054"), ("Контакты", "+996 880 722 722, shirinbg@mail.ru")]
    rw = "".join(f'<div class="rv" style="--d:{i*.04:.2f}s"><dt>{k}</dt><dd{" class=\"is-tbd\"" if v == "—" else ""}>{v}</dd></div>' for i, (k, v) in enumerate(rows))
    # (иконка, цвет, заголовок, подпись, файл в assets/docs без .pdf или None — тогда карточка ведёт в «Контакты»)
    docs = [("license", "o", "Лицензия на строительно-монтажные работы", "КРО-2 № 011192 от 14.12.2023, бессрочная", "sbg-license-smr"),
            ("filedoc", "b", "Свидетельство о государственной перерегистрации", "ГПЮ № 0036347 от 10.03.2020", "sbg-registration"),
            ("filedoc", "g", "Регистрационная карта налогоплательщика", "Форма STI-025 от 23.12.2026", "sbg-tax-registration-sti-025"),
            ("filedoc", "b", "Регистрационные сведения о налогоплательщике", "Форма STI-024 от 13.02.2023", "sbg-tax-registration-sti-024"),
            ("cert", "o", "Сертификат внутреннего аудитора ISO 9001, 14001, 45001", "Нурбек Абдырахманов, до 11.09.2029", "sbg-certificate-ims-auditor"),
            ("cert", "g", "Сертификаты ISO компании", "В процессе оформления", None),
            ("handshake", "o", "Авторизационные письма HUBER, GRAF, Xylem", "Партнёрские документы", None)]
    def doc_card(i, k, c, t, m, f):
        if f:
            url = f"{A}docs/{f}.pdf"
            size = os.path.getsize(os.path.join(HERE, "..", "assets", "docs", f + ".pdf")) / 1048576
            mb = f"{size:.1f}".replace(".", ",")
            pv = f'<a class="cdoc__pv" href="{url}" target="_blank" rel="noopener" aria-label="Открыть: {t}"><span class="cdoc__chip">PDF</span><span class="cdoc__sheet cdoc__sheet--img"><img src="{A}docs/preview/{f}.jpg" alt="" loading="lazy"></span></a>'
            act = f'<a class="cdoc__dl" href="{url}" download aria-label="Скачать: {t}">{ic("download")}Скачать, {mb} МБ</a>'
        else:
            pv = f'<span class="cdoc__pv"><span class="cdoc__sheet c-{c}">{ic(k)}</span></span>'
            act = f'<a class="cdoc__dl" href="{R}contacts/">Запросить</a>'
        return f'''<li class="cdoc rv" style="--d:{(i%4)*.08:.2f}s">
      {pv}
      <b>{t}</b><span class="cdoc__m">{m}</span>
      {act}</li>'''
    dc = "".join(doc_card(i, *d) for i, d in enumerate(docs))
    pol = [("shield", "o", "Качество", "Сертифицированные материалы и собственная лаборатория контроля качества."),
           ("hardhat", "b", "Охрана труда", "Контролируем соблюдение требований безопасности на каждом объекте."),
           ("leaf", "g", "Экология", "Поддерживаем зелёную экономику, зелёную энергетику и энергоэффективность.")]
    pl = "".join(f'<li class="tile tile--pr rv" style="--d:{i*.08:.2f}s"><span class="ichex ichex--{c}"><svg class="ichex__bg"><use href="#hx"/></svg>{ic(k)}</span><b class="tile__t">{t}</b><span class="tile__s">{s}</span></li>' for i, (k, c, t, s) in enumerate(pol))
    intl = [("Азиатский банк развития (АБР)", "Капитальный ремонт ЛЭП Кызыл-Кыя и Баткен", "2023", "Кыргызстан"),
            ("HUBER SE, Otto Graf GmbH", "Поставка оборудования, рабочий визит в Германию", "—", "Германия"),
            ("Xylem", "Поставка насосного и очистного оборудования", "—", "США")]
    tr = "".join(f'<tr class="rv" style="--d:{i*.05:.2f}s">' + "".join(f'<td{" class=\"is-tbd\"" if v == "—" else ""} data-h="{h}">{v}</td>' for v, h in zip(r, ("Партнёр / институт", "Проект", "Год", "Страна"))) + "</tr>" for i, r in enumerate(intl))
    return f'''{hero(R, A, "industrial-lg.jpg", crumbs([("Главная", R), ("О компании", R + "corp/about/"), ("Документы", None)], R), [("Документы и качество", False)],
        "Регистрационные документы, лицензии, сертификаты и партнёрские письма для заказчиков, тендерных комиссий и международных партнёров.",
        [btn_dl("Скачать профиль компании", R + "contacts/")], pos="50% 50%")}

<div class="duo2 duo2--req">
  <section class="panel sec creq">
    {kicker("РЕКВИЗИТЫ")}
    {h2("Регистрация", "и реквизиты")}
    <dl class="creq__list">{rw}</dl>
  </section>
  <section class="panel cpdf">
    {hexgrid(748, 800, 300, 560, -60, "hexgrid cpdf__grid")}
    {kicker("ПРОФИЛЬ КОМПАНИИ", True)}
    <h2 class="h2 h2--light rv">Презентация SBG <span>для заказчиков и партнёров</span></h2>
    <p class="cpdf__s rv">Направления, ресурсы, выполненные объекты и партнёры компании в одном файле.</p>
    {btn_dl("Скачать PDF", R + "contacts/", "white", "rv")}
  </section>
</div>

<section class="panel sec">
  {kicker("ДЛЯ ТЕНДЕРОВ")}
  {h2("Лицензии", "и сертификаты")}
  <ul class="cdocs">{dc}</ul>
</section>

<section class="panel sec">
  {kicker("ПОЛИТИКИ")}
  {h2("Качество,", "охрана труда и экология")}
  <ul class="tiles3 hscroll">{pl}</ul>
</section>

<section class="panel sec">
  {kicker("МЕЖДУНАРОДНОЕ СОТРУДНИЧЕСТВО")}
  {h2("Проекты", "с международным участием")}
  <table class="cintl"><thead><tr><th>Партнёр / институт</th><th>Проект</th><th>Год</th><th>Страна</th></tr></thead><tbody>{tr}</tbody></table>
</section>

{ctaband("ДЛЯ ТЕНДЕРОВ И ЗАКУПОК", "Нужен пакет документов для тендера?", "Укажите, для какого проекта нужны реквизиты, разрешительные документы или письма партнёров.", btn("Запросить документы", R + "contacts/"), "blue")}'''

# =================== Шаблон страницы объекта ===================
def project(R, A):
    html = B.uzgen(R, A)
    facts = [("Заказчик", "—"), ("Финансирование", "—"), ("Роль SBG", "—"), ("Направление", "Очистные сооружения (КОС)"),
             ("Мощность", "2 400 м³/сутки"), ("Сроки", "2024–2025"), ("Местоположение", "Узген, Ошская область"), ("Оборудование", "—")]
    fl = "".join(f'<div class="rv" style="--d:{(i%4)*.06:.2f}s"><dt>{k}</dt><dd{" class=\"is-tbd\"" if v == "—" else ""}>{v}</dd></div>' for i, (k, v) in enumerate(facts))
    block = f'''<section class="panel sec">
  {kicker("ПАСПОРТ ОБЪЕКТА")}
  {h2("Ключевые факты")}
  <dl class="cfacts">{fl}</dl>
</section>

'''
    i = html.index('<div class="gallery">')
    return html[:i] + block + html[i:]

PAGES = [
 ("corp/about/", "О компании", "Shirin Business Group: компания в цифрах, история с 2018 года, руководство, принципы, стратегия и ресурсы.", "about/", about_corp),
 ("corp/documents/", "Документы и качество", "Реквизиты, лицензии, сертификаты, политики и международные проекты Shirin Business Group.", "about/", documents),
 ("corp/project/", "Очистные сооружения в Узгене", "Шаблон страницы объекта SBG: ключевые факты, состав работ и фото.", "portfolio/", project),
]

def finish(path):
    """Подключает corp.css и закрывает превью от индексации."""
    f = os.path.join(B.ROOT, path, "index.html")
    h = open(f, encoding="utf-8").read()
    depth = path.count("/")
    R = "../" * depth
    h = h.replace('<script>document.documentElement', f'<link rel="stylesheet" href="{R}corp/corp.css?v={CORP_VER}">\n  <meta name="robots" content="noindex, nofollow">\n  <script>document.documentElement', 1)
    h = h.replace("правьте генератор, а не этот файл", "превью для согласования; генератор tools/build_v5_corp.py")
    open(f, "w", encoding="utf-8").write(h)

if __name__ == "__main__":
    for p in PAGES:
        B.page(*p)
        finish(p[0])
