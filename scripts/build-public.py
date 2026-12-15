"""Generate the shared pricing and blog pages and the homepage editorial sections."""
import json
import re
from html import escape as E, unescape

from author_profile import PORTRAIT, PROFILE, PROFILE_PATHS, author_avatar, author_name, author_person
from case_cards import IMAGES, ORDERED, VARIANTS, case_card
from location_map import HOME_EMBED, HOME_TITLE, render_location_map
from public_content import PUBLIC, ARTICLES, CASE_ROUTES, FAQ_TITLES, article_inline, article_routes, faq, repair_rows, sections
from shared_chrome import (
    ANALYTICS, AUTHOR, AUTHOR_ID, BASE, BUSINESS_ID, LANGUAGES, NAV, NAVIGATION, ROOT, WHATSAPP, LOCALES,
    business_entity, chrome, footer, get, home_source, language_links, path, pdr_service_id, section_cta, update_sitemap,
)

BLOG_LABEL = {'pl': 'Czytaj artykuł', 'ru': 'Читать статью', 'en': 'Read article'}
REVIEWS = json.loads((ROOT / 'scripts/reviews-content.json').read_text())
BRAND_LOGOS = (
    ('Milwaukee', 'milwaukee-logo.svg'),
    ('A-1 Tool', 'a1-tool-logo.svg'),
    ('Dentcraft', 'dentcraft-logo.svg'),
    ('KECO', 'keco-logo.svg'),
)
ABOUT_ICONS = {
    'paintbrush': '<path d="m17 3 4 4L10 18l-4-4L17 3Z"/><path d="m6 14 4 4c-2.1 3.8-5.8 4.1-8 2 0-2.5 1.6-4.8 4-6Z"/>',
    'layers': '<path d="m12 2 8 4-8 4-8-4 8-4Z"/><path d="m4 10 8 4 8-4"/><path d="m4 14 8 4 8-4"/>',
    'shield-check': '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11Z"/><path d="m9 12 2 2 4-4"/>',
    'scan-search': '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><circle cx="11" cy="11" r="3"/><path d="m16 16-2.2-2.2"/>',
    'calculator': '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M8 10h.01M12 10h.01M8 14h.01M12 14h.01M8 18h.01M12 18h.01"/>',
    'wrench': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.1-3.1a6 6 0 0 1-7.9 7.9l-7 7a2.1 2.1 0 0 1-3-3l7-7a6 6 0 0 1 7.9-7.9l-3.1 3.1Z"/>',
    'clipboard-check': '<rect x="8" y="3" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14H4V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
}
REVIEWS_LABEL = {'pl': 'Opinie naszych klientów', 'ru': 'Отзывы наших клиентов', 'en': 'Customer reviews'}
REVIEWS_CTA = {
    'pl': 'Zobacz wszystkie opinie w Google',
    'ru': 'Все отзывы в Google', 'en': 'See all Google reviews',
}
READ_MORE = {'pl': 'Czytaj więcej', 'ru': 'Читать полностью', 'en': 'Read more'}
PREVIOUS = {'pl': 'Poprzednie opinie', 'ru': 'Предыдущие отзывы', 'en': 'Previous reviews'}
NEXT = {'pl': 'Następne opinie', 'ru': 'Следующие отзывы', 'en': 'Next reviews'}
CLOSE = {'pl': 'Zamknij', 'ru': 'Закрыть', 'en': 'Close'}
REVIEWS_URL = ('https://www.google.com/maps/place/PDR+Gloss+Garage/@51.0435085,17.1110256,17z/data=!4m8!3m7!1s0x470fdd3747204c3d:0x936f829b79a43aa3!8m2!3d51.0435085!4d17.1110256!9m1!1b1!16s%2Fg%2F11w9y2j07d')


def photo(variants, alt, sizes, eager=False):
    first, largest = variants[0], variants[-1]
    srcset = ', '.join(f'{image["file"]} {image["width"]}w' for image in variants)
    loading = 'eager' if eager else 'lazy'
    priority = ' fetchpriority="high"' if eager else ''
    return f'<img src="{first["file"]}" srcset="{srcset}" sizes="{sizes}" width="{largest["width"]}" height="{largest["height"]}" alt="{E(alt)}" loading="{loading}" decoding="async"{priority}>'


def article_card(article, lang, heading):
    d = article[lang]
    href = article_routes(article)[lang]
    cover = photo(article['images'], d['alt'], '(min-width: 981px) 25vw, (min-width: 621px) 50vw, 100vw') if article.get('images') else ''
    meta = [d['date']]
    if d.get('card_category'):
        meta.append(d['card_category'])
    meta.append(AUTHOR['name'])
    if d.get('card_author_role'):
        meta.append(d['card_author_role'])
    return (f'<article class="card blog-card">{cover}<{heading} class="blog-card__title">{E(d.get("card_title", d["h1"]))}</{heading}>'
            f'<p class="blog-card__meta"><time datetime="{article["published"]}">{E(d["date"])}</time> · {E(" · ".join(meta[1:]))}</p>'
            f'<p class="blog-card__description">{E(d.get("card_description", d["description"]))}</p><a class="btn btn--black" href="{href}">{E(d.get("card_cta", BLOG_LABEL[lang]))}</a></article>')


def intro(title, text=''):
    lead = f'<p class="case-lead">{E(text)}</p>' if text else ''
    return f'<section class="section"><div class="container case-heading"><h1>{E(title)}</h1>{lead}</div></section>'


def action(href, label, style='red'):
    return f'<a class="btn btn--{style}" href="{href}">{E(label)}</a>'


def write_page(lang, translations, section, title, description, heading, content, graph, parents=(), image='/images/og-image.jpg', lastmod=None, image_alt='', extras=''):
    source = home_source(lang)
    href = translations[lang]
    url = BASE + href
    crumbs = [(NAV[lang][0], path(lang)), *parents, (heading, href)]
    trail = ''.join(f'<li><a href="{link}">{E(label)}</a></li>' for label, link in crumbs[:-1])
    aria = {'pl':'Ścieżka nawigacji','ru':'Навигационная цепочка','en':'Breadcrumb'}[lang]
    breadcrumb = f'<nav class="container case-breadcrumbs" aria-label="{aria}"><ol>{trail}<li aria-current="page">{E(heading)}</li></ol></nav>'
    graph.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'item': BASE + link}
        for i, (label, link) in enumerate(crumbs, 1)
    ]})
    graph[0]['breadcrumb'] = {'@id': url + '#breadcrumbs'}
    meta = f'<title>{E(title)}</title><meta name="description" content="{E(description)}"><link rel="canonical" href="{url}">\n' + language_links(translations)
    tags = {'type': 'article' if parents else 'website', 'title': title, 'description': description, 'url': url, 'image': BASE + image,
            'locale': LOCALES[lang], 'locale:alternate': 'ru_RU' if lang == 'pl' else 'pl_PL'}
    if image_alt:
        tags['image:alt'] = image_alt
    meta += ''.join(f'<meta property="og:{key}" content="{E(value)}">\n' for key, value in tags.items())
    meta += ''.join(f'<meta name="twitter:{key}" content="{E(tags[key])}">\n' for key in ('title', 'description', 'image'))
    meta += '<meta name="twitter:card" content="summary_large_image">\n'
    if lastmod:
        meta += f'<meta property="article:modified_time" content="{lastmod}">\n'
    head = re.sub(r'<!-- BEGIN GENERATED SEARCH -->.*?<!-- END GENERATED SEARCH -->\n?', '', source, flags=re.S)
    fonts = get(r'<link rel="preconnect".*?</head>', head).removesuffix('</head>')
    fonts = re.sub(r'<link rel="alternate" hreflang="[^"]+"[^>]*>\s*|<meta property="og:locale:alternate"[^>]*>\s*', '', fonts)
    fonts = fonts.replace('<link rel="stylesheet" href="/styles/reviews.css">', '')
    pagefooter = footer(lang, source)
    mobile = get(r'<nav class="mobile-bottom-nav".*?</nav>', source)
    schema = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')
    document = (f'<!doctype html>\n<html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">\n{meta}'
                '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
                f'{fonts}{ANALYTICS}{NAVIGATION}{extras}<script type="application/ld+json">{schema}</script></head>\n'
                f'<body class="case-page modern-page">{chrome(lang, section, source, translations)}<main>{breadcrumb}{content}</main>{pagefooter}{mobile}</body></html>\n')
    directory = ROOT / href.strip('/')
    directory.mkdir(parents=True, exist_ok=True)
    (directory / 'index.html').write_text(document)


def page_entity(entity_type, href, title, description, lang):
    url = BASE + href
    return {'@type': entity_type, '@id': url + '#webpage', 'url': url, 'name': title, 'description': description,
            'inLanguage': lang, 'isPartOf': {'@id': BASE + '/#website'}, 'publisher': {'@id': BASE + '/#business'}}


def pricing_page(lang, translations):
    d = PUBLIC[lang]['pricing']
    page = page_entity('WebPage', translations[lang], d['title'], d['description'], lang)
    cards, services = [], []
    minimum = {'pl':'Od','ru':'От','en':'From'}[lang]
    currency = 'PLN' if lang == 'en' else 'zł'
    for (key, price), service in zip(PUBLIC['prices'].items(), d['services'], strict=True):
        cards.append(f'<article class="card pricing-card"><h2>{E(service["name"])}</h2><p class="pricing-card__price">{minimum} {price} {currency}</p><p>{E(service["description"])}</p></article>')
        services.append({'@type': 'Offer', 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': price, 'priceCurrency': 'PLN'},
                         'itemOffered': {'@type': 'Service', '@id': page['url'] + '#' + key, 'name': service['name'],
                                         'description': service['description'], 'provider': {'@id': BASE + '/#business'}}})
    catalog = {'@type': 'OfferCatalog', '@id': page['url'] + '#pricing', 'name': d['h1'], 'itemListElement': services}
    page['mainEntity'] = {'@id': catalog['@id']}
    content = (intro(d['h1'], d['intro']) + f'<section class="container"><div class="pricing-grid">{"".join(cards)}</div><p class="pricing-note">{E(d["note"])}</p></section>'
               f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(d["estimate_title"])}</h2><p>{E(d["estimate_text"])}</p>'
               + (f'<p>{inline_html(d["estimate_article"], lang)}</p>' if d.get('estimate_article') else '') + f'<div class="case-actions">{action(WHATSAPP, d["estimate_label"])}{action(path(lang,"realizacje/"), d["cases_label"],"outline")}</div></div></section>')
    write_page(lang, translations, 'cennik/', d['title'], d['description'], d['h1'], content, [page, catalog])


def table_markup(columns, rows, label):
    header = ''.join(f'<th scope="col">{E(label)}</th>' for label in columns)
    return f'<div class="repair-table" role="region" aria-label="{E(label)}" tabindex="0"><table><thead><tr>{header}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def repair_table(article, lang):
    rows = []
    for name, url, duration, cost in repair_rows(article, lang):
        name = f'<a href="{url}">{E(name)}</a>' if url else E(name)
        rows.append(f'<tr><th scope="row">{name}</th><td>{E(duration)}</td><td>{E(cost)}</td></tr>')
    label = {'pl':'Przykłady napraw PDR','ru':'Примеры ремонта PDR','en':'PDR repair examples'}[lang]
    return table_markup(article[lang]['table_headings'], rows, label)


def inline_html(text, lang):
    external = {}
    def reserve(match):
        token = f'__GG_EXTERNAL_LINK_{len(external)}__'
        external[token] = (match.group(1), match.group(2))
        return token
    text = re.sub(r'\[([^\[\]]+)\]\((https?://[^)\s]+)\)', reserve, text)
    rendered = article_inline(text, lang, lambda label, href: f'<a href="{E(href)}">{E(label)}</a>', E)
    for token, (label, href) in external.items():
        rendered = rendered.replace(token, f'<a href="{E(href)}" rel="noopener noreferrer">{E(label)}</a>')
    return rendered


def editorial_table(block, lang, label):
    headings, _, *rows = [[cell.strip() for cell in line.strip('|').split('|')] for line in block.splitlines()]
    rendered = []
    for name, *cells in rows:
        values = ''.join(f'<td>{inline_html(cell, lang)}</td>' for cell in cells)
        rendered.append(f'<tr><th scope="row">{inline_html(name, lang)}</th>{values}</tr>')
    return table_markup(headings, rendered, label)


def article_html(article, lang):
    output = []
    section_heading = article[lang]['h1']
    blocks = sections(article, lang)
    for index, block in enumerate(blocks):
        block = block.strip()
        if not block:
            continue
        if block == '{{repair_examples}}':
            output.append(repair_table(article, lang))
        elif block == '{{comparison_stats}}':
            facts = article[lang]['comparison_stats']
            output.append('<dl class="about-page__facts">' + ''.join(
                f'<div><dt>{E(label)}</dt><dd>{E(value)}</dd></div>' for label, value in facts
            ) + '</dl>')
        elif block.startswith('| '):
            output.append(editorial_table(block, lang, section_heading))
        elif block.startswith(('## ', '### ')):
            level, text = block.split(' ', 1)
            if level == '##':
                section_heading = text
            marker = ' id="article-faq"' if text == FAQ_TITLES[lang] else ''
            output.append(f'<h{len(level)}{marker}>{E(text)}</h{len(level)}>')
        elif block.startswith('!['):
            match = re.fullmatch(r'!\[(.*?)\]\((/[^\s)]+)\)', block)
            if match:
                alt, src = match.groups()
                image = IMAGES.get(src.lstrip('/'))
                dimensions = f' width="{image["width"]}" height="{image["height"]}"' if image else ''
                variants = next((items for items in VARIANTS.values() if any('/' + item['file'] == src for item in items)), None)
                if variants:
                    variants = [dict(item, file='/' + item['file']) for item in variants]
                    image_html = photo(variants, alt, '(min-width: 832px) 800px, 100vw').replace('<img ', '<img class="article-content__inline-image" ')
                else:
                    image_html = f'<img class="article-content__inline-image" src="{E(src)}"{dimensions} alt="{E(alt)}" loading="lazy" decoding="async">'
                caption = ''
                if index + 1 < len(blocks) and blocks[index + 1].startswith('{{caption:'):
                    caption = blocks[index + 1][10:-2]
                    blocks[index + 1] = ''
                caption_html = f'<figcaption>{E(caption)}</figcaption>' if caption else ''
                output.append(f'<figure class="article-content__figure">{image_html}{caption_html}</figure>')
            else:
                output.append(f'<p>{inline_html(block, lang)}</p>')
        elif block.startswith('- '):
            output.append('<ul>' + ''.join(f'<li>{inline_html(line[2:], lang)}</li>' for line in block.splitlines()) + '</ul>')
        elif block.startswith('1. '):
            output.append('<ol>' + ''.join(f'<li>{inline_html(line.split(". ", 1)[1], lang)}</li>' for line in block.splitlines()) + '</ol>')
        elif block.startswith('{{caption:'):
            output.append(f'<p class="article-image-caption">{E(block[10:-2])}</p>')
        else:
            bold = re.fullmatch(r'\*\*(.+?)\*\*', block, re.S)
            output.append(f'<p><strong>{E(bold.group(1))}</strong></p>' if bold else f'<p>{inline_html(block, lang)}</p>')
    return ''.join(output)


def blog_article(lang, article):
    d = article[lang]
    translations = article_routes(article)
    page = page_entity('WebPage', translations[lang], d['title'], d['description'], lang)
    publisher = {'@id': BUSINESS_ID}
    post = {'@type': 'BlogPosting', '@id': page['url'] + '#article', 'url': page['url'], 'headline': d['h1'], 'description': d['description'],
            'datePublished': article['published'], 'dateModified': article['modified'], 'inLanguage': lang,
            'mainEntityOfPage': {'@id': page['@id']}, 'publisher': publisher, 'author': {'@id': AUTHOR_ID},
            'about': [{'@id': pdr_service_id(lang)}]}
    if article.get('about'):
        post['articleSection'] = article.get('article_section', {}).get(lang, 'PDR')
        post['about'].extend({'@type': 'Thing', 'name': name} for name in article['about'])
    if article.get('citations'):
        post['citation'] = article['citations']
    if article.get('examples'):
        post['mentions'] = [{'@id': BASE + CASE_ROUTES[slug][lang] + '#article'} for slug in article['examples']]
    questions = [{'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}}
                 for question, answer in faq(article, lang)]
    graph = [page, post]
    if questions:
        graph.append({'@type': 'FAQPage', '@id': page['url'] + '#article-faq', 'inLanguage': lang, 'mainEntity': questions})
    cover = ''
    image = '/images/og-image.jpg'
    if article.get('images'):
        image = article['images'][-1]['file']
        cover_image = photo(article['images'], d['alt'], '(min-width: 832px) 800px, 100vw', eager=True)
        if article['images'][-1]['height'] > article['images'][-1]['width']:
            cover_image = cover_image.replace('<img ', '<img style="display:block;width:100%;height:auto;aspect-ratio:auto;object-fit:contain" ')
        cover = f'<div class="article-cover" style="aspect-ratio:auto">{cover_image}</div>' if article.get('preserve_cover_ratio') else f'<div class="article-cover">{cover_image}</div>'
        image_data = article['images'][-1]
        post['image'] = {'@type': 'ImageObject', 'url': BASE + image, 'contentUrl': BASE + image,
                         'caption': d.get('image_caption', d['alt']), 'width': image_data['width'],
                         'height': image_data['height']}
    cta_title, cta_text, cta, *extra = d['cta']
    pricing_action = cases_link = ''
    if d.get('cta_buttons'):
        buttons = []
        for index, button in enumerate(d['cta_buttons']):
            target = button['target']
            href = WHATSAPP if target == 'whatsapp' else path(lang, target + '/')
            buttons.append(action(href, button['label'], 'red' if index == 0 else 'outline'))
        pricing_action = ''.join(buttons)
        extra = []
    if extra:
        pricing, cases = extra
        pricing_action = action(path(lang,"cennik/"), pricing,"outline")
        cases_link = f'<p class="article-related"><a href="{path(lang,"realizacje/")}">{E(cases)}</a></p>'
    byline = (f'<div class="article-byline author-profile">{author_avatar(lang)}<p><strong>{author_name(lang)}</strong><br>{E(d.get("author_role", AUTHOR[lang]))} | Gloss Garage<br>'
              f'<time datetime="{article["published"]}">{d["date"]}</time></p></div>')
    sources = ''.join(f'<li><a href="{E(item["url"])}" rel="noopener">{E(item["title"])}</a><p>{E(item["note"])}</p></li>' for item in d.get('sources', []))
    source_heading = {'pl':'Źródła i założenia porównania','ru':'Источники и допущения сравнения','en':'Sources and comparison assumptions'}[lang]
    source_section = (f'<section class="article-sources"><h2>{source_heading}</h2><ul>{sources}</ul></section>' if sources else '')
    content = (f'<section class="section"><div class="container case-heading"><h1>{E(d["h1"])}</h1>{byline}</div></section>'
               f'<article class="container article-content">{cover}{article_html(article, lang)}{source_section}</article>'
               f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(cta_title)}</h2><p>{inline_html(cta_text, lang)}</p>'
               f'<div class="case-actions">{action(WHATSAPP, cta)}{pricing_action}</div>{cases_link}</div></section>')
    write_page(lang, translations, f'blog/{d["slug"]}/', d['title'], d['description'], d['h1'], content, graph,
               parents=[(NAV[lang][3], path(lang, 'blog/'))], image=image, lastmod=article['modified'])


def paragraphs(texts):
    return ''.join(f'<p>{E(text)}</p>' for text in texts)


def about_cards(items, icons=()):
    return ''.join(f'<article class="card">{f"""<i class="fas fa-{icons[i]}" aria-hidden="true"></i>""" if icons else ""}'
                   f'<h3>{E(title)}</h3>{paragraphs(texts)}</article>' for i, (title, *texts) in enumerate(items))


def about_detail_cards(items, kind):
    icons = ('paintbrush', 'layers', 'shield-check') if kind == 'principles' else ('scan-search', 'calculator', 'wrench', 'clipboard-check')
    cards = []
    for index, (title, text) in enumerate(items):
        icon = f'<svg class="about-page__line-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ABOUT_ICONS[icons[index]]}</svg>'
        if kind == 'process':
            title = re.sub(r'^\d{2}\.\s*', '', title)
            top = f'<div class="about-page__step-top">{icon}<span class="about-page__step-number">{index + 1:02}</span></div>'
            card_class = 'about-page__process-card'
        else:
            top = icon
            card_class = 'about-page__principle-card'
        cards.append(f'<article class="card {card_class}">{top}<h3>{E(title)}</h3><p>{E(text)}</p></article>')
    return ''.join(cards)


def about_section(title, body):
    return f'<section class="section"><div class="container"><h2>{E(title)}</h2>{body}</div></section>'


def about_faq(lang, faq_data):
    items = []
    for index, (question, answer) in enumerate(faq_data['items'], 1):
        question_id = f'about-question-{index}'
        answer_id = f'about-answer-{index}'
        items.append(f'<section class="pdr-faq__item"><h3 class="pdr-faq__question"><button class="pdr-faq__trigger" type="button" id="{question_id}" aria-expanded="true" aria-controls="{answer_id}">'
                     f'<span class="pdr-faq__number" aria-hidden="true">{index:02d}</span><span class="pdr-faq__text">{E(question)}</span><span class="pdr-faq__icon" aria-hidden="true">+</span>'
                     f'</button></h3><div class="pdr-faq__answer" id="{answer_id}"><div class="pdr-faq__answer-inner"><p>{inline_html(answer, lang)}</p></div></div></section>')
    return (f'<section class="section pdr-faq" id="faq" aria-labelledby="about-faq-title"><div class="container">'
            f'<div class="section__head pdr-faq__heading"><h2 id="about-faq-title">{E(faq_data["title"])}</h2></div>'
            f'<div class="pdr-faq__list">{"".join(items)}</div></div></section>')


def about_page(lang, articles):
    data = PROFILE[lang]
    hero = data['hero']
    about_url = PROFILE_PATHS[lang]
    case_url = path(lang, 'realizacje/')
    blog_url = path(lang, 'blog/')
    byline = f'<p class="about-page__name"><strong>{AUTHOR["name"]}</strong><br>{AUTHOR[lang]} | Gloss Garage</p>'
    picture = photo(PROFILE['images'], data['alt'], '(min-width: 981px) min(45vw, 525px), 100vw', eager=True)
    stats = ''.join(f'<div class="about-page__fact"><dd>{E(value)}</dd><dt>{E(label)}</dt></div>' for value, label in hero['facts'])
    content = (f'<section class="section about-page__intro"><div class="container"><div class="about-page__hero">'
               f'<div class="about-page__heading"><p class="section__label">{E(hero["eyebrow"])}</p><h1>{E(hero["h1"])}</h1></div>'
               f'<div class="about-page__portrait">{picture}</div><div class="about-page__bio">{byline}{paragraphs(hero["intro"])}'
               f'<div class="case-actions">{action(WHATSAPP, hero["primary"])}{action(case_url, hero["secondary"], "outline")}</div></div></div>'
               f'<dl class="about-page__facts">{stats}</dl></div></section>')
    approach = data['approach']
    content += about_section(approach['title'], f'<div class="about-page__copy">{paragraphs(approach["paragraphs"])}</div>')
    equipment = data['equipment']
    brands = ''.join(f'<li class="card about-page__brand"><img src="/images/tool-brands/{filename}" width="160" height="48" alt="{E(name)}" loading="lazy" decoding="async"></li>' for name, filename in BRAND_LOGOS)
    equipment_body = (f'<div class="about-page__copy">{paragraphs(equipment["intro"])}</div>'
                      f'<div class="about-page__grid">{about_cards(equipment["features"], ("wrench", "grip", "lightbulb", "hammer"))}</div>'
                      f'<div class="about-page__copy"><h3>{E(equipment["brands_title"])}</h3></div>'
                      f'<ul class="about-page__brands" role="list">{brands}</ul>'
                      f'<div class="about-page__copy"><p>{E(equipment["brands_note"])}</p></div>')
    content += about_section(equipment['title'], equipment_body)
    for key in ('principles', 'process'):
        section = data[key]
        content += about_section(section['title'], f'<div class="about-page__grid about-page__grid--{key}">{about_detail_cards(section["items"], key)}</div>')
    cases = ''.join(case_card(slug, row, lang, compact=True) for slug, row in [item for item in ORDERED if item[1].get('publicationDate')][:4])
    latest = ''.join(article_card(article, lang, 'h3') for article in [item for item in articles if item.get('author', AUTHOR['name']) == AUTHOR['name']][:3])
    for key, route, cards, grid in (('cases', case_url, cases, 'case-cards home-list__grid'), ('blog', blog_url, latest, 'home-list__grid about-page__blog')):
        section = data[key]
        content += (f'<section class="section home-list"><div class="container"><h2>{E(section["title"])}</h2>'
                    f'<div class="about-page__copy">{paragraphs(section["intro"])}</div>'
                    f'<div class="{grid}">{cards}</div>{section_cta(route, section["cta"])}</div></section>')
    content += about_faq(lang, data['faq'])
    cta = data['cta']
    content += (f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(cta["title"])}</h2><p>{E(cta["text"])}</p>'
                f'{byline}<div class="case-actions">{action(WHATSAPP, cta["primary"])}{action(path(lang, "cennik/"), cta["secondary"], "outline")}</div></div></section>')
    page = page_entity('AboutPage', about_url, data['title'], data['description'], lang)
    page.update(mainEntity={'@id': AUTHOR_ID}, about={'@id': BUSINESS_ID})
    page_url = BASE + about_url
    faqs = [{'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': article_inline(answer, lang, lambda label, href: label)}}
            for question, answer in data['faq']['items']]
    graph = [page, author_person(lang), business_entity(home_source(lang)),
             {'@type': 'FAQPage', '@id': page_url + '#faq', 'url': page_url + '#faq',
             'inLanguage': lang, 'isPartOf': {'@id': page['@id']}, 'mainEntity': faqs}]
    write_page(lang, PROFILE_PATHS, 'o-nas/', data['title'], data['description'], NAV[lang][4],
               f'<div class="about-page">{content}</div>', graph, image=PORTRAIT['file'], image_alt=data['alt'],
               extras='<script src="/js/faq.js" defer></script>')


def homepage_hero(lang):
    h = PUBLIC[lang]['hero']
    image = photo(PUBLIC['hero_images'], h['alt'], '(min-width: 981px) min(100vw, 1293px), 100vw', eager=True)
    stats = ''.join(f'<div><dt>{E(value)}</dt><dd>{E(label)}</dd></div>' for value, label in h['stats'])
    first, second = h['h1']
    return f'''<section class="home-hero">
        <div class="home-hero__stage">
          <div class="container home-hero__inner">
            <div class="home-hero__copy">
              <p class="home-hero__label">{E(h["eyebrow"])}</p>
              <h1 class="home-hero__title"><span>{E(first)}</span> <span>{E(second)}</span> <span class="home-hero__accent">{E(h["accent"])}</span></h1>
              <p class="home-hero__text">{E(h["description"])}</p>
              <div class="home-hero__actions">{action(WHATSAPP,h["estimate"])}{action(path(lang,"realizacje/"),h["cases"],"outline")}</div>
            </div>
          </div>
          <div class="home-hero__media">{image}</div>
        </div>
        <div class="home-hero__strip"><dl class="container home-hero__stats">{stats}</dl></div>
      </section>'''


def homepage(lang, articles):
    target = ROOT / path(lang).strip('/') / 'index.html'
    source = target.read_text()
    source = re.sub(r'<section class="home-hero">.*?</section>', lambda _: homepage_hero(lang), source, count=1, flags=re.S)
    title, lead, link = PUBLIC[lang]['latest_blog']
    cards = ''.join(article_card(article, lang, 'h3') for article in articles[:4])
    featured = (f'<section class="section home-list" id="latest-blog"><div class="container"><div class="section__head"><h2>{E(title)}</h2><p>{E(lead)}</p></div>'
                f'<div class="home-list__grid home-list__grid--centered">{cards}</div>{section_cta(path(lang,"blog/"), link)}</div></section>')
    source = re.sub(r'<section class="section home-list" id="latest-blog">.*?</section>\s*', '', source, flags=re.S)
    source = source.replace('<section class="section pdr-faq" id="faq"', featured + '\n      <section class="section pdr-faq" id="faq"', 1)
    source = re.sub(r'<section class="section gg-reviews" id="reviews".*?</section>\s*', '', source, flags=re.S)
    review_cards = ''
    for raw_card in REVIEWS[lang]:
        quote = re.search(r'<blockquote>(.*?)</blockquote>', raw_card, re.S)
        plain_quote = unescape(re.sub(r'<[^>]+>', '', quote.group(1))) if quote else ''
        if len(plain_quote) > 210:
            name = re.search(r'<strong>(.*?)</strong>', raw_card, re.S)
            label = f'{READ_MORE[lang]}: {unescape(name.group(1))}' if name else READ_MORE[lang]
            button = (f'<button class="gg-review-more" type="button" data-review-more '
                      f'aria-haspopup="dialog" aria-controls="review-dialog" aria-label="{E(label)}">{READ_MORE[lang]}</button>')
            raw_card = raw_card.replace('</article>', button + '</article>')
        review_cards += raw_card
    review_label = REVIEWS_LABEL[lang]
    review_cards = (f'<section class="section gg-reviews" id="reviews" aria-labelledby="reviews-title"><div class="container">'
                    f'<div class="section__head"><h2 id="reviews-title">{review_label}</h2></div>'
                    f'<div class="gg-reviews-carousel"><button class="gg-reviews-arrow gg-reviews-arrow--prev" type="button" data-review-prev aria-label="{PREVIOUS[lang]}" disabled>‹</button>'
                    f'<div class="gg-reviews-track" tabindex="0" aria-label="{review_label}">{review_cards}</div>'
                    f'<button class="gg-reviews-arrow gg-reviews-arrow--next" type="button" data-review-next aria-label="{NEXT[lang]}">›</button></div>'
                    f'<div class="gg-reviews-indicators" data-review-indicators role="group" aria-label="{review_label}"></div>'
                    f'<dialog class="gg-review-dialog" id="review-dialog" aria-labelledby="review-dialog-title"><div class="gg-review-dialog__head"><h3 id="review-dialog-title"></h3>'
                    f'<button class="gg-review-dialog__close" type="button" data-review-close aria-label="{CLOSE[lang]}">×</button></div><blockquote id="review-dialog-text"></blockquote></dialog>'
                    f'<div class="home-list__cta"><a class="btn btn--red gg-reviews-google" href="{REVIEWS_URL}" target="_blank" rel="noopener noreferrer">{REVIEWS_CTA[lang]}</a></div>'
                    f'</div></section>')
    case_end = re.search(r'<section class="section home-list" id="latest-cases">.*?</section>', source, re.S)
    if not case_end:
        raise ValueError(f'Missing latest cases section in {lang} homepage')
    source = source[:case_end.end()] + '\n      ' + review_cards + source[case_end.end():]
    if '/styles/reviews.css' not in source:
        source = source.replace('</head>', '<link rel="stylesheet" href="/styles/reviews.css">\n</head>', 1)
    if '/js/reviews.js' not in source:
        source = source.replace('</body>', '<script src="/js/reviews.js" defer></script>\n</body>', 1)
    source = re.sub(r'(<section class="map"[^>]*>).*?(</section>)',
                    lambda m: m[1] + '\n        ' + render_location_map(lang, HOME_EMBED, HOME_TITLE[lang], show_directions=True) + '\n      ' + m[2],
                    source, count=1, flags=re.S)
    source = re.sub(r'<link rel="alternate" hreflang="[^"]+"[^>]*>\s*', '', source)
    source = source.replace('</head>', language_links({code: path(code) for code in LANGUAGES}) + '</head>', 1)
    target.write_text(source)


def main():
    sitemap = ROOT / 'sitemap.xml'
    sitemap.write_text(re.sub(r'<url>\s*<loc>https://gg-pdr\.pl/(?:ru/|en/)?</loc>.*?</url>\s*', '', sitemap.read_text(), flags=re.S))
    update_sitemap('HOME PAGES', [({lang: path(lang) for lang in LANGUAGES}, None)])
    prices = {lang: path(lang, 'cennik/') for lang in LANGUAGES}
    blog = {lang: path(lang, 'blog/') for lang in LANGUAGES}
    articles = sorted(ARTICLES.values(), key=lambda article: article['published'], reverse=True)
    for lang in LANGUAGES:
        homepage(lang, articles)
        about_page(lang, articles)
        pricing_page(lang, prices)
        title, description = PUBLIC[lang]['blog']
        cards = ''.join(article_card(article, lang, 'h2') for article in articles)
        graph = [page_entity('CollectionPage', blog[lang], title, description, lang)]
        graph[0]['hasPart'] = [{'@id': BASE + article_routes(article)[lang] + '#article'} for article in articles]
        write_page(lang, blog, 'blog/', title, description, title,
                   intro(title, description) + f'<section class="section"><div class="container blog-grid">{cards}</div></section>', graph)
        for article in articles:
            blog_article(lang, article)
    update_sitemap('PRICING AND BLOG', [(prices, PUBLIC['updated']), (blog, PUBLIC['updated']),
                                        *((article_routes(article), article['modified']) for article in articles)])
    update_sitemap('ABOUT PAGES', [(PROFILE_PATHS, PROFILE['modified'])])
    error = ROOT / '404.html'
    source = error.read_text()
    home = home_source('pl')
    source = re.sub(r'<header\b.*?</header>\s*|<nav class="mobile-bottom-nav".*?</nav>\s*', '', source, flags=re.S)
    source = source.replace('<body>', '<body>\n' + chrome('pl', '', home, error=True))
    source = source.replace('</body>', get(r'<nav class="mobile-bottom-nav".*?</nav>', home) + '\n</body>')
    if NAVIGATION not in source:
        source = source.replace('</head>', '<link rel="stylesheet" href="/styles/modernization.css">\n'
                                '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">\n' +
                                NAVIGATION + '\n</head>')
    error.write_text(source)
    print(f'Generated pricing, blog and {len(articles)} article(s) in three languages')


if __name__ == '__main__':
    main()
