"""Shared public navigation and multilingual site paths."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://gg-pdr.pl'
BUSINESS_ID = BASE + '/#business'
LANGUAGES = ('pl', 'ru', 'en')
LOCALES = {'pl':'pl_PL', 'ru':'ru_RU', 'en':'en_GB'}
EN_SECTIONS = {'realizacje':'case-studies', 'cennik':'pricing', 'o-nas':'about', 'kontakt':'contact', 'polityka-prywatnosci':'privacy-policy'}
NAV = {
    'pl': ('Strona główna', 'Realizacje', 'Cennik', 'Blog', 'O nas', 'Kontakt'),
    'ru': ('Главная', 'Наши работы', 'Цены', 'Блог', 'О нас', 'Контакты'),
    'en': ('Home', 'Case studies', 'Pricing', 'Blog', 'About', 'Contact'),
}
SECTIONS = ('', 'realizacje/', 'cennik/', 'blog/', 'o-nas/', 'kontakt/')
AUTHOR = {'name': 'Serhii Zadorozhnii', 'pl': 'Mistrz PDR', 'ru': 'Мастер PDR', 'en': 'PDR specialist'}
AUTHOR_ID = BASE + '/#serhii-zadorozhnii'
ANALYTICS = '<script src="/js/analytics-consent.js" defer></script>'
NAVIGATION = '<script src="/js/navigation.js" defer></script>'
WHATSAPP = 'https://wa.me/380667835184'


def path(lang, section=''):
    if lang == 'en':
        first, sep, rest = section.partition('/')
        return '/en/' + EN_SECTIONS.get(first, first) + sep + rest
    return ('/ru/' if lang == 'ru' else '/') + section


def pdr_service_id(lang):
    return BASE + path(lang) + '#pdr-service'


def home_source(lang):
    return (ROOT / path(lang).strip('/') / 'index.html').read_text()


def business_entity(source):
    for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
        data = json.loads(raw)
        if data.get('@type') == 'AutoRepair' and data.get('@id') == BUSINESS_ID:
            data.pop('@context', None)
            return data
    raise ValueError(f'Missing homepage business definition {BUSINESS_ID}')


def get(pattern, source):
    return re.search(pattern, source, re.S).group()


def footer(lang, source):
    markup = get(r'<footer\b.*?</footer>', source)
    label = {'pl':'Ustawienia prywatności','ru':'Настройки конфиденциальности','en':'Privacy settings'}[lang]
    settings = f'<button type="button" class="analytics-settings" data-analytics-settings hidden>{label}</button>'
    policy_label = {'pl':'Polityka prywatności i cookies','ru':'Политика конфиденциальности и cookies','en':'Privacy and cookie policy'}[lang]
    policy_path = path(lang, 'polityka-prywatnosci/')
    previous_copyright = r'<p class="footer__copyright">.*?</p>'
    return re.sub(previous_copyright, lambda m: (
        '<p class="footer__copyright"><span>©</span><span class="footer__copyright-text">'
        f'<span>2026 Gloss Garage</span><a href="{policy_path}">{policy_label}</a>{settings}</span></p>'
    ), markup, count=1)


def section_cta(href, label):
    return f'<div class="home-list__cta"><a class="btn btn--black" href="{href}">{html.escape(label)}</a></div>'


def chrome(lang, section, source, translations=None, error=False):
    translations = translations or {code: path(code, section) for code in LANGUAGES}
    if 'en' not in translations:
        translations = dict(translations, en=path('en', section))
    original = get(r'<header\b.*?</header>', source)
    logo = get(r'<a\b[^>]+class="logo"[^>]*>.*?</a>', original)
    phone = get(r'<a\b[^>]+class="btn btn--black header__phone"[^>]*>.*?</a>', original)
    current = path(lang, section)
    parent = section.split('/')[0] + '/' if section else ''
    nav_label, languages, menu = (
        ('Nawigacja', 'Wybór języka', 'Menu główne') if lang == 'pl'
        else ('Навигация', 'Выбор языка', 'Главное меню')
    )
    if lang == 'en': nav_label, languages, menu = 'Navigation', 'Choose language', 'Main menu'
    items = []
    for target, label in zip(SECTIONS, NAV[lang]):
        href = path(lang, target)
        state = ''
        if not error and href == current:
            state = ' aria-current="page"'
        elif not error and target == parent:
            state = ' class="header__section-active"'
        items.append(f'<a href="{href}"{state}><span>{label}</span></a>')
    options = []
    for code, label in zip(LANGUAGES, ('PL — Polski', 'RU — Русский', 'EN — English')):
        state = ' aria-current="page"' if code == lang and not error else ''
        options.append(f'<a href="{translations[code]}" lang="{code}" hreflang="{code}"{state}>{label}</a>')
    return f'''<header class="header">
  <div class="container header__inner">
    {logo}
    <nav id="site-navigation" class="header__nav" aria-label="{nav_label}">{''.join(items)}</nav>
    <details class="header__languages" aria-label="{languages}">
      <summary aria-label="{languages}: {lang.upper()}">{lang.upper()}</summary>
      <div class="header__language-links">{''.join(options)}</div>
    </details>
    <button class="header__toggle" type="button" aria-label="{menu}" aria-expanded="false" aria-controls="site-navigation"><span aria-hidden="true"></span></button>
    {phone}
  </div>
</header>'''


def language_links(translations):
    return ''.join(f'<link rel="alternate" hreflang="{code}" href="{BASE}{translations[code if code != "x-default" else "pl"]}">\n'
                   for code in (*translations, 'x-default'))


def update_sitemap(section, pages):
    sitemap = ROOT / 'sitemap.xml'
    content = sitemap.read_text()
    content = re.sub(rf'\s*<!-- {section} START -->.*?<!-- {section} END -->', '', content, flags=re.S)
    lines = [f'\n  <!-- {section} START -->']
    for translations, lastmod in pages:
        for locale in translations:
            lines += ['  <url>', f'    <loc>{BASE}{translations[locale]}</loc>']
            if lastmod:
                lines += [f'    <lastmod>{lastmod}</lastmod>']
            lines += [f'    <xhtml:link rel="alternate" hreflang="{lang}" href="{BASE}{translations[lang if lang != "x-default" else "pl"]}" />'
                      for lang in (*translations, 'x-default')]
            lines += ['  </url>']
    lines += [f'  <!-- {section} END -->\n']
    sitemap.write_text(content.replace('</urlset>', '\n'.join(lines) + '</urlset>'))
