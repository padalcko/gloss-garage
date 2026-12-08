"""Generate the shared pricing and blog pages and the homepage editorial sections."""
import json
import re
from html import escape as E

from author_profile import PORTRAIT, PROFILE, PROFILE_PATHS, author_avatar, author_name, author_person
from case_cards import ORDERED, case_card
from location_map import HOME_EMBED, HOME_TITLE, render_location_map
from public_content import PUBLIC, ARTICLES, FAQ_TITLES, article_inline, article_routes, faq, repair_rows, sections
from shared_chrome import (
    ANALYTICS, AUTHOR, AUTHOR_ID, BASE, BUSINESS_ID, LANGUAGES, NAV, NAVIGATION, ROOT, WHATSAPP,
    business_entity, chrome, footer, get, home_source, language_links, path, pdr_service_id, section_cta, update_sitemap,
)

BLOG_LABEL = {'pl': 'Czytaj artykuł', 'ru': 'Читать статью'}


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
    return (f'<article class="card blog-card">{cover}<{heading}>{E(d["h1"])}</{heading}>'
            f'<p class="blog-card__meta"><time datetime="{article["published"]}">{E(d["date"])}</time> · {AUTHOR["name"]}</p>'
            f'<p>{E(d.get("card_description", d["description"]))}</p><a class="btn btn--black" href="{href}">{BLOG_LABEL[lang]}</a></article>')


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
    aria = 'Ścieżka nawigacji' if lang == 'pl' else 'Навигационная цепочка'
    breadcrumb = f'<nav class="container case-breadcrumbs" aria-label="{aria}"><ol>{trail}<li aria-current="page">{E(heading)}</li></ol></nav>'
    graph.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumbs', 'itemListElement': [
        {'@type': 'ListItem', 'position': i, 'name': label, 'item': BASE + link}
        for i, (label, link) in enumerate(crumbs, 1)
    ]})
    graph[0]['breadcrumb'] = {'@id': url + '#breadcrumbs'}
    meta = f'<title>{E(title)}</title><meta name="description" content="{E(description)}"><link rel="canonical" href="{url}">\n' + language_links(translations)
    tags = {'type': 'article' if parents else 'website', 'title': title, 'description': description, 'url': url, 'image': BASE + image,
            'locale': 'pl_PL' if lang == 'pl' else 'ru_RU', 'locale:alternate': 'ru_RU' if lang == 'pl' else 'pl_PL'}
    if image_alt:
        tags['image:alt'] = image_alt
    meta += ''.join(f'<meta property="og:{key}" content="{E(value)}">\n' for key, value in tags.items())
    meta += ''.join(f'<meta name="twitter:{key}" content="{E(tags[key])}">\n' for key in ('title', 'description', 'image'))
    meta += '<meta name="twitter:card" content="summary_large_image">\n'
    if lastmod:
        meta += f'<meta property="article:modified_time" content="{lastmod}">\n'
    head = re.sub(r'<!-- BEGIN GENERATED SEARCH -->.*?<!-- END GENERATED SEARCH -->\n?', '', source, flags=re.S)
    fonts = get(r'<link rel="preconnect".*?</head>', head).removesuffix('</head>')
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
    minimum = 'Od' if lang == 'pl' else 'От'
    for (key, price), service in zip(PUBLIC['prices'].items(), d['services'], strict=True):
        cards.append(f'<article class="card pricing-card"><h2>{E(service["name"])}</h2><p class="pricing-card__price">{minimum} {price} zł</p><p>{E(service["description"])}</p></article>')
        services.append({'@type': 'Offer', 'priceSpecification': {'@type': 'PriceSpecification', 'minPrice': price, 'priceCurrency': 'PLN'},
                         'itemOffered': {'@type': 'Service', '@id': page['url'] + '#' + key, 'name': service['name'],
                                         'description': service['description'], 'provider': {'@id': BASE + '/#business'}}})
    catalog = {'@type': 'OfferCatalog', '@id': page['url'] + '#pricing', 'name': d['h1'], 'itemListElement': services}
    page['mainEntity'] = {'@id': catalog['@id']}
    content = (intro(d['h1'], d['intro']) + f'<section class="container"><div class="pricing-grid">{"".join(cards)}</div><p class="pricing-note">{E(d["note"])}</p></section>'
               f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(d["estimate_title"])}</h2><p>{E(d["estimate_text"])}</p>'
               f'<div class="case-actions">{action(WHATSAPP, d["estimate_label"])}{action(path(lang,"realizacje/"), d["cases_label"],"outline")}</div></div></section>')
    write_page(lang, translations, 'cennik/', d['title'], d['description'], d['h1'], content, [page, catalog])


def table_markup(columns, rows, label):
    header = ''.join(f'<th scope="col">{E(label)}</th>' for label in columns)
    return f'<div class="repair-table" role="region" aria-label="{E(label)}" tabindex="0"><table><thead><tr>{header}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def repair_table(article, lang):
    rows = []
    for name, url, duration, cost in repair_rows(article, lang):
        name = f'<a href="{url}">{E(name)}</a>' if url else E(name)
        rows.append(f'<tr><th scope="row">{name}</th><td>{E(duration)}</td><td>{E(cost)}</td></tr>')
    label = 'Przykłady napraw PDR' if lang == 'pl' else 'Примеры ремонта PDR'
    return table_markup(article[lang]['table_headings'], rows, label)


def inline_html(text, lang):
    return article_inline(text, lang, lambda label, href: f'<a href="{E(href)}">{E(label)}</a>', E)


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
    for block in sections(article, lang):
        block = block.strip()
        if not block:
            continue
        if block == '{{repair_examples}}':
            output.append(repair_table(article, lang))
        elif block.startswith('| '):
            output.append(editorial_table(block, lang, section_heading))
        elif block.startswith(('## ', '### ')):
            level, text = block.split(' ', 1)
            if level == '##':
                section_heading = text
            marker = ' id="article-faq"' if text == FAQ_TITLES[lang] else ''
            output.append(f'<h{len(level)}{marker}>{E(text)}</h{len(level)}>')
        elif block.startswith('- '):
            output.append('<ul>' + ''.join(f'<li>{inline_html(line[2:], lang)}</li>' for line in block.splitlines()) + '</ul>')
        elif block.startswith('1. '):
            output.append('<ol>' + ''.join(f'<li>{inline_html(line.split(". ", 1)[1], lang)}</li>' for line in block.splitlines()) + '</ol>')
        else:
            output.append(f'<p>{inline_html(block, lang)}</p>')
    return ''.join(output)


def blog_article(lang, article):
    d = article[lang]
    translations = article_routes(article)
    page = page_entity('WebPage', translations[lang], d['title'], d['description'], lang)
    publisher = {'@id': BUSINESS_ID}
    post = {'@type': 'BlogPosting', '@id': page['url'] + '#article', 'headline': d['h1'], 'description': d['description'],
            'datePublished': article['published'], 'dateModified': article['modified'], 'inLanguage': lang,
            'mainEntityOfPage': {'@id': page['@id']}, 'publisher': publisher, 'author': {'@id': AUTHOR_ID},
            'about': [{'@id': pdr_service_id(lang)}]}
    if article.get('about'):
        post['articleSection'] = 'PDR'
        post['about'].extend({'@type': 'Thing', 'name': name} for name in article['about'])
    questions = [{'@type': 'Question', 'name': question, 'acceptedAnswer': {'@type': 'Answer', 'text': answer}}
                 for question, answer in faq(article, lang)]
    graph = [page, post]
    if questions:
        graph.append({'@type': 'FAQPage', '@id': page['url'] + '#article-faq', 'inLanguage': lang, 'mainEntity': questions})
    cover = ''
    image = '/images/og-image.jpg'
    if article.get('images'):
        image = article['images'][-1]['file']
        cover = f'<div class="article-cover">{photo(article["images"], d["alt"], "(min-width: 832px) 800px, 100vw", eager=True)}</div>'
        post['image'] = {'@type': 'ImageObject', 'url': BASE + image}
    cta_title, cta_text, cta, *extra = d['cta']
    pricing_action = cases_link = ''
    if extra:
        pricing, cases = extra
        pricing_action = action(path(lang,"cennik/"), pricing,"outline")
        cases_link = f'<p class="article-related"><a href="{path(lang,"realizacje/")}">{E(cases)}</a></p>'
    byline = (f'<div class="article-byline author-profile">{author_avatar(lang)}<p><strong>{author_name(lang)}</strong><br>{AUTHOR[lang]} | Gloss Garage<br>'
              f'<time datetime="{article["published"]}">{d["date"]}</time></p></div>')
    content = (f'<section class="section"><div class="container case-heading"><h1>{E(d["h1"])}</h1>{byline}</div></section>'
               f'<article class="container article-content">{cover}{article_html(article, lang)}</article>'
               f'<section class="section contact case-cta"><div class="container case-copy"><h2>{E(cta_title)}</h2><p>{inline_html(cta_text, lang)}</p>'
               f'<div class="case-actions">{action(WHATSAPP, cta)}{pricing_action}</div>{cases_link}</div></section>')
    write_page(lang, translations, f'blog/{d["slug"]}/', d['title'], d['description'], d['h1'], content, graph,
               parents=[(NAV[lang][3], path(lang, 'blog/'))], image=image, lastmod=article['modified'])


def paragraphs(texts):
    return ''.join(f'<p>{E(text)}</p>' for text in texts)


def about_cards(items, icons=()):
    return ''.join(f'<article class="card">{f"""<i class="fas fa-{icons[i]}" aria-hidden="true"></i>""" if icons else ""}'
                   f'<h3>{E(title)}</h3>{paragraphs(texts)}</article>' for i, (title, *texts) in enumerate(items))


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
    stats = ''.join(f'<div><dt>{E(label)}</dt><dd>{E(value)}</dd></div>' for value, label in hero['facts'])
    content = (f'<section class="section about-page__intro"><div class="container"><div class="about-page__hero">'
               f'<div class="about-page__heading"><p class="section__label">{E(hero["eyebrow"])}</p><h1>{E(hero["h1"])}</h1></div>'
               f'<div class="about-page__portrait">{picture}</div><div class="about-page__bio">{byline}{paragraphs(hero["intro"])}'
               f'<div class="case-actions">{action(WHATSAPP, hero["primary"])}{action(case_url, hero["secondary"], "outline")}</div></div></div>'
               f'<dl class="about-page__facts">{stats}</dl></div></section>')
    approach = data['approach']
    content += about_section(approach['title'], f'<div class="about-page__copy">{paragraphs(approach["paragraphs"])}</div>')
    equipment = data['equipment']
    brands = ''.join(f'<li class="card">{E(brand)}</li>' for brand in PROFILE['brands'])
    equipment_body = (f'<div class="about-page__copy">{paragraphs(equipment["intro"])}</div>'
                      f'<div class="about-page__grid">{about_cards(equipment["features"], ("wrench", "grip", "lightbulb", "hammer"))}</div>'
                      f'<div class="about-page__copy"><h3>{E(equipment["brands_title"])}</h3></div>'
                      f'<ul class="about-page__brands" role="list">{brands}</ul>'
                      f'<div class="about-page__copy"><p>{E(equipment["brands_note"])}</p></div>')
    content += about_section(equipment['title'], equipment_body)
    for key in ('principles', 'process'):
        section = data[key]
        content += about_section(section['title'], f'<div class="about-page__grid about-page__grid--{key}">{about_cards(section["items"])}</div>')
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
    source = re.sub(r'(<section class="map"[^>]*>).*?(</section>)',
                    lambda m: m[1] + '\n        ' + render_location_map(lang, HOME_EMBED, HOME_TITLE[lang], show_directions=True) + '\n      ' + m[2],
                    source, count=1, flags=re.S)
    target.write_text(source)


def main():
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
    print(f'Generated pricing, blog and {len(articles)} bilingual article(s)')


if __name__ == '__main__':
    main()
