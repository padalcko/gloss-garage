"""Generate the new AI resources from the same data used by the public pages."""
import json

from public_content import ARTICLE_LINK, ARTICLES, CASES, CASE_ROUTES, PUBLIC, article_inline, article_link_url, article_routes, minutes_label, repair_rows
from shared_chrome import AUTHOR, AUTHOR_ID, BASE, LANGUAGES, ROOT, WHATSAPP, path

AUTHOR_KEY = 'serhii-zadorozhnii'


def md_link(label, url):
    return f'[{label}]({url})' if url else label


def table(headings, rows):
    return '\n'.join(['| ' + ' | '.join(headings) + ' |', '| ' + ' | '.join('---' for _ in headings) + ' |',
                      *('| ' + ' | '.join(row) + ' |' for row in rows)])


def services():
    for index, (key, price) in enumerate(PUBLIC['prices'].items()):
        entry = {'id': key, 'price_from': price, 'currency': 'PLN', 'pricing_type': 'starting_price'}
        for lang in LANGUAGES:
            pricing = PUBLIC[lang]['pricing']
            localized = pricing['services'][index]
            entry.update({f'name_{lang}': localized['name'], f'description_{lang}': localized['description'],
                          f'url_{lang}': BASE + path(lang, 'cennik/'), f'conditions_{lang}': pricing['note']})
        yield entry


def article_facts(article):
    if 'key_facts' in article:
        return {'statements': article['key_facts']}
    examples = [CASES[key] for key in article['examples'] if key in CASES and CASES[key].get('publicationDate')]
    prices = [row['repairCostPLN'] for row in examples if row.get('repairCostPLN') is not None]
    minutes = [row['repairDurationMinutes'] for row in examples if row.get('repairDurationMinutes') is not None]
    return {
        'pdr_price_from': PUBLIC['prices']['pdr'], 'currency': 'PLN',
        'documented_repair_price_range': [min(prices), max(prices)] if prices else None,
        'documented_repair_duration_minutes': [min(minutes), max(minutes)] if minutes else None,
        'examples_are_individual_completed_repairs': True,
        'final_quote_depends_on_damage_and_required_work': True,
        'pdr_may_preserve_paint_when_damage_is_suitable': True,
    }


def article_markdown(text, lang):
    return article_inline(text, lang, lambda label, href: md_link(label, BASE + href))


def editorial_links(article, lang):
    data = article[lang]
    routes = {}
    for match in ARTICLE_LINK.finditer(data['body'] + '\n' + data['cta'][1]):
        _, kind, target = match.groups()
        if kind == 'article':
            routes[article_link_url(kind, target, lang)] = ARTICLES[target][lang]['h1']
    for slug in article['examples']:
        if slug in CASES and CASES[slug].get('publicationDate'):
            routes[CASE_ROUTES[slug][lang]] = CASES[slug][lang].get('car', CASES[slug]['car'])
    return ' · '.join(md_link(title, BASE + href) for href, title in routes.items())


def new_resources():
    pricing = ['Official website: ' + md_link(BASE + '/', BASE + '/'), 'Pricing pages:\n\n' +
               '\n'.join('- ' + md_link(BASE + path(lang, 'cennik/'), BASE + path(lang, 'cennik/')) for lang in LANGUAGES),
               'Currency: PLN']
    service_data = list(services())
    for lang, language, prefix, note in (
        ('pl', 'Polish', 'od', 'Podane ceny są cenami początkowymi. Ostateczna wycena zależy od stanu samochodu, charakteru uszkodzenia i zakresu prac.'),
        ('ru', 'Russian', 'от', 'Указанные цены являются начальными. Окончательная стоимость зависит от состояния автомобиля, характера повреждения и объёма работ.'),
    ):
        pricing.extend([f'## {language}', '\n'.join(f'- {s["name_"+lang]}: {prefix} {s["price_from"]} PLN.' for s in service_data), note])
    prices = [
        [md_link(row['pl'].get('car', row['car']), BASE + CASE_ROUTES[slug]['pl']),
         minutes_label(row['repairDurationMinutes'], 'pl'), f'{row["repairCostPLN"]} PLN']
        for slug, row in CASES.items() if row.get('publicationDate') and row.get('repairCostPLN') is not None
        and row.get('repairDurationMinutes') is not None
    ]
    pricing.extend(['## Documented repair examples', table(['Samochód', 'Czas naprawy', 'Koszt'], prices),
                    '## Pricing limitations', 'Starting prices are not fixed quotes.',
                    'Documented repair prices apply to individual completed repairs and do not guarantee the same price for other vehicles.'])
    yield 'ai/pricing.md', 'Gloss Garage — Pricing', BASE + '/cennik/', '\n\n'.join(pricing)

    blog = [md_link(PUBLIC[lang]['blog'][0], BASE + path(lang, 'blog/')) + '\n\n' + PUBLIC[lang]['blog'][1] for lang in LANGUAGES]
    blog.append('Autor: ' + AUTHOR['name'] + ' — ' + AUTHOR['pl'] + ' / ' + AUTHOR['ru'] + ', Gloss Garage.')
    for article in sorted(ARTICLES.values(), key=lambda row: row['published'], reverse=True):
        facts = article_facts(article)
        for lang, href in article_routes(article).items():
            data = article[lang]
            canonical = BASE + href
            md_url = canonical + 'index.md'
            blog.extend([f'## {data["h1"]}', data.get('card_description', data['description']), f'{article["published"]} · ' + md_link('HTML', canonical) + ' · ' + md_link('Markdown', md_url)])
            article_body = article_markdown(data['body'], lang)
            if '{{repair_examples}}' in article_body:
                display_rows = ([md_link(name, url), duration, price] for name, url, duration, price in repair_rows(article, lang))
                article_body = article_body.replace('{{repair_examples}}', table(data['table_headings'], display_rows))
            cover = f'![{data["alt"]}]({BASE}{article["images"][-1]["file"]})' if article.get('images') else ''
            metadata = f'{md_link("HTML", canonical)}\n\n{AUTHOR["name"]} — {AUTHOR[lang]} | Gloss Garage\n\n{data["date"]} ({article["published"]})'
            cta_title, cta_text, cta, *extra = data['cta']
            closing = [f'## {cta_title}', article_markdown(cta_text, lang), md_link(cta, WHATSAPP)]
            if extra:
                pricing_label, cases_label = extra
                closing.append(md_link(pricing_label, BASE + path(lang, 'cennik/')) + ' · ' + md_link(cases_label, BASE + path(lang, 'realizacje/')))
            article_end = '\n\n'.join(closing)
            if 'key_facts' in article:
                metadata += '\n\n' + ('Język: polski (pl).' if lang == 'pl' else 'Язык: русский (ru).')
                blog.append(('Powiązane materiały: ' if lang == 'pl' else 'Связанные материалы: ') + editorial_links(article, lang))
            yield href.lstrip('/') + 'index.md', data['h1'], canonical, '\n\n'.join(filter(None, (metadata, cover, article_body, article_end)))
        if 'statements' in facts:
            blog.extend(['### Key facts', '\n'.join('- ' + item for item in facts['statements'])])
            continue
        cost = '–'.join(map(str, facts['documented_repair_price_range'])) if facts['documented_repair_price_range'] else None
        minutes = '–'.join(map(str, facts['documented_repair_duration_minutes'])) if facts['documented_repair_duration_minutes'] else None
        related = [md_link(CASES[slug]['car'], BASE + CASE_ROUTES[slug]['pl']) for slug in article['examples']
                   if slug in CASES and CASES[slug].get('publicationDate')]
        blog.extend(['### Documented pricing', f'PDR starting price: {facts["pdr_price_from"]} PLN.'])
        if cost:
            blog.append(f'Documented repair examples: {cost} PLN.')
        if minutes:
            blog.append(f'Documented repair duration: {minutes} minutes.')
        blog.extend(['Prices and durations refer to individual completed repairs. Final quotes depend on damage characteristics and required work.',
                     'PDR may preserve existing paint when the damage is suitable for the method.',
                     'Related realizations: ' + ', '.join(related)])
    yield 'ai/blog.md', 'Gloss Garage — Blog', BASE + '/blog/', '\n\n'.join(blog)


def catalog(pages, business, company, resources):
    image_rows = json.loads((ROOT / 'docs/image-audit.json').read_text())
    realizations = []
    for slug, row in CASES.items():
        if not row.get('publicationDate'):
            continue
        make, model = row['car'].split(' ', 1)
        images = []
        for image in image_rows:
            if image['slug'] != slug:
                continue
            full = image['variants'][-1]
            index = image['number'] - 1
            images.append({'url': BASE + '/' + full['file'], 'width': full['width'], 'height': full['height'],
                           'alt': {lang: row[lang]['alts'][index] for lang in LANGUAGES}})
        prices = row.get('repairCostPLN')
        repair_result = {}
        localized = {}
        for lang in LANGUAGES:
            data = row[lang]
            localized[lang] = {'title': data['h1'], 'damage_description': data['damage']}
            result = next((text for title, text in data['sections']
                           if title.startswith(('Efekt', 'Rezultat', 'Результат'))), None)
            if result:
                repair_result[lang] = result
        urls = {lang: BASE + CASE_ROUTES[slug][lang] for lang in LANGUAGES}
        realizations.append({'id': slug, 'vehicle_make': make, 'vehicle_model': model, 'vehicle_name': row['car'],
                             'service': 'pdr', 'damage_location': row.get('damageLocation'),
                             'damage_description': {lang: row[lang]['damage'] for lang in LANGUAGES},
                             'repair_method': 'Paintless Dent Repair', 'repair_result': repair_result or None,
                             'repair_duration_minutes': row.get('repairDurationMinutes'), 'repair_price': prices,
                             'currency': 'PLN' if prices is not None else None, 'city': row.get('location'),
                             'publication_date': row['publicationDate'], 'technician_id': AUTHOR_KEY,
                             'images': images, 'localized_content': localized, 'url_pl': urls['pl'], 'url_ru': urls['ru'],
                             'markdown_urls': {lang: url + 'index.md' for lang, url in urls.items()}})
    articles = []
    for key, article in ARTICLES.items():
        urls = {lang: BASE + href for lang, href in article_routes(article).items()}
        articles.append({'id': key, 'title_pl': article['pl']['h1'], 'title_ru': article['ru']['h1'],
                         'summary_pl': article['pl']['description'], 'summary_ru': article['ru']['description'],
                         'url_pl': urls['pl'], 'url_ru': urls['ru'], 'author_id': AUTHOR_KEY,
                         'date_published': article['published'], 'date_modified': article['modified'],
                         'topic': article.get('topic', 'Paintless Dent Repair pricing'), 'key_facts': article_facts(article),
                         'related_realization_ids': [slug for slug in article['examples'] if slug in CASES and CASES[slug].get('publicationDate')],
                         'related_service_ids': ['pdr'], 'markdown_urls': {lang: url + 'index.md' for lang, url in urls.items()}})
    service_data = list(services())
    return {
        'schema_version': '1.0', 'updated_at': PUBLIC['updated'], 'website': BASE + '/', 'languages': list(LANGUAGES),
        'business': {'id': business['@id'], 'name': business['name'], 'legal_name': company[0],
                     'address': {key: value for key, value in business['address'].items() if key != '@type'},
                     'telephone': business['telephone'], 'email': business.get('email'), 'service_area': business['areaServed'],
                     'social_links': business['sameAs'], 'identifiers': {'NIP': company[1], 'REGON': company[2]},
                     'url': business['url']},
        'services': service_data,
        'pricing': {'currency': 'PLN', 'urls': {lang: BASE + path(lang, 'cennik/') for lang in LANGUAGES},
                    'services': [s['id'] for s in service_data], 'completed_repair_prices': 'realizations[].repair_price'},
        'pages': [{'url': page['url'], 'language': page['lang'], 'title': page['title']} for page in pages],
        'realizations': realizations, 'articles': articles,
        'authors': [{'id': AUTHOR_KEY, 'schema_id': AUTHOR_ID, 'name': AUTHOR['name'], 'role_pl': AUTHOR['pl'],
                     'role_ru': AUTHOR['ru'], 'organization': business['name']}],
        'ai_resources': [{'title': title, 'url': BASE + '/' + resource, 'canonical_source': canonical}
                         for resource, (title, canonical) in resources.items()] +
                        [{'url': BASE + '/llms.txt'}, {'url': BASE + '/llms-full.txt'}, {'url': BASE + '/ai-catalog.json'}],
    }
