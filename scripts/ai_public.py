"""Generate the new AI resources from the same data used by the public pages."""
import json
import re

from author_profile import PORTRAIT, PROFILE, PROFILE_PATHS
from case_cards import ORDERED
from public_content import ARTICLE_LINK, ARTICLES, CASES, CASE_ROUTES, PUBLIC, article_inline, article_link_url, article_routes, minutes_label, repair_rows
from shared_chrome import AUTHOR, AUTHOR_ID, BASE, BUSINESS_ID, ROOT, WHATSAPP, path, pdr_service_id
from shared_chrome import LANGUAGES

AUTHOR_KEY = 'serhii-zadorozhnii'


def md_link(label, url):
    return f'[{label}]({url})' if url else label


def table(headings, rows):
    return '\n'.join(['| ' + ' | '.join(headings) + ' |', '| ' + ' | '.join('---' for _ in headings) + ' |',
                      *('| ' + ' | '.join(row) + ' |' for row in rows)])


def services():
    for index, (key, price) in enumerate(PUBLIC['prices'].items()):
        entry = {'id': key, 'price_from': price, 'currency': 'PLN', 'pricing_type': 'starting_price'}
        if key == 'pdr':
            entry['schema_id'] = {lang: pdr_service_id(lang) for lang in LANGUAGES}
        for lang in LANGUAGES:
            pricing = PUBLIC[lang]['pricing']
            localized = pricing['services'][index]
            entry.update({f'name_{lang}': localized['name'], f'description_{lang}': localized['description'],
                          f'url_{lang}': BASE + path(lang, 'cennik/'), f'conditions_{lang}': pricing['note']})
        yield entry


def article_facts(article):
    if 'key_facts' in article:
        if isinstance(article['key_facts'], dict):
            return article['key_facts']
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
    rendered = article_inline(text, lang, lambda label, href: md_link(label, BASE + href))
    return re.sub(r'\]\((/images/[^)]+)\)', lambda match: '](' + BASE + match.group(1) + ')', rendered)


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


def about_resources():
    cases = [(slug, row) for slug, row in ORDERED if row.get('publicationDate')][:4]
    latest = sorted((article for article in ARTICLES.values() if article.get('author', AUTHOR['name']) == AUTHOR['name']),
                    key=lambda article: article['published'], reverse=True)[:3]
    for lang in ('pl', 'ru'):
        d = PROFILE[lang]
        ru = lang == 'ru'
        canonical = BASE + PROFILE_PATHS[lang]
        bio = AUTHOR['name'] + ' — ' + AUTHOR[lang] + ' | Gloss Garage'
        portrait = f'![{d["alt"]}]({BASE}{PORTRAIT["file"]})'
        faq_text = ['### ' + question + '\n\n' + article_markdown(answer, lang) for question, answer in d['faq']['items']]
        facts = '\n'.join(f'- {label}: {value}' for value, label in d['hero']['facts'])
        profile = [md_link('HTML', canonical), 'Язык: русский (ru).' if ru else 'Język: polski (pl).',
                   f'`{canonical}#webpage` · `{AUTHOR_ID}` · `{BUSINESS_ID}`',
                   PROFILE['published'], d['hero']['eyebrow'], portrait, bio, *d['hero']['intro'],
                   md_link(d['hero']['primary'], WHATSAPP) + ' · ' + md_link(d['hero']['secondary'], BASE + path(lang, 'realizacje/')), facts]
        approach, equipment = d['approach'], d['equipment']
        profile.extend(['## ' + approach['title'], *approach['paragraphs'], '## ' + equipment['title'], *equipment['intro']])
        for title, *texts in equipment['features']:
            profile.extend(['### ' + title, *texts])
        profile.extend(['### ' + equipment['brands_title'], ' · '.join(PROFILE['brands']), equipment['brands_note']])
        for key in ('principles', 'process'):
            section = d[key]
            profile.append('## ' + section['title'])
            for title, *texts in section['items']:
                profile.extend(['### ' + title, *texts])
        profile.extend(['## ' + d['cases']['title'], *d['cases']['intro']])
        case_links = []
        for slug, row in cases:
            title = row[lang].get('card_model', row['car'])
            duration = row.get('repairDurationMinutes')
            price = row.get('repairCostPLN')
            parts = [md_link(title, BASE + CASE_ROUTES[slug][lang]), row['publicationDate']]
            if duration is not None:
                parts.append(minutes_label(duration, lang))
            if price is not None:
                parts.append(f'{price} zł')
            case_links.append('- ' + ' · '.join(parts))
        profile.extend(['\n'.join(case_links), md_link(d['cases']['cta'], BASE + path(lang, 'realizacje/'))])
        profile.extend(['## ' + d['blog']['title'], *d['blog']['intro']])
        article_links = []
        for article in latest:
            localized = article[lang]
            article_links.append('- ' + md_link(localized['h1'], BASE + article_routes(article)[lang]) + ' · ' +
                                 localized['date'] + ' · ' + AUTHOR['name'] + '\n  ' +
                                 localized.get('card_description', localized['description']))
        profile.extend(['\n'.join(article_links), md_link(d['blog']['cta'], BASE + path(lang, 'blog/')),
                        '## ' + d['faq']['title'], *faq_text, '## ' + d['cta']['title'], d['cta']['text'], bio,
                        md_link(d['cta']['primary'], WHATSAPP) + ' · ' + md_link(d['cta']['secondary'], BASE + path(lang, 'cennik/'))])
        yield PROFILE_PATHS[lang].lstrip('/') + 'index.md', d['hero']['h1'], canonical, '\n\n'.join(profile)


def about_summary():
    blocks = []
    for lang in LANGUAGES:
        d = PROFILE[lang]
        canonical = BASE + PROFILE_PATHS[lang]
        links = [md_link(d['cases']['cta'], BASE + path(lang, 'realizacje/')),
                 md_link(d['blog']['cta'], BASE + path(lang, 'blog/')),
                 md_link(d['cta']['secondary'], BASE + path(lang, 'cennik/'))]
        blocks.extend(['## ' + d['hero']['eyebrow'], md_link(d['hero']['h1'], canonical) + ' · ' + md_link('Markdown', canonical + 'index.md'),
                       AUTHOR['name'] + ' — ' + AUTHOR[lang] + ' | Gloss Garage', d['person_description'],
                       md_link(d['alt'], BASE + PORTRAIT['file']),
                       '### ' + d['equipment']['title'], *d['equipment']['intro'],
                       '### ' + d['principles']['title'], '\n'.join('- ' + title for title, *_ in d['principles']['items']),
                       '### ' + d['process']['title'], '\n'.join('- ' + title for title, *_ in d['process']['items']),
                       '### ' + d['faq']['title'],
                       '\n\n'.join(f'**{question}**\n\n{article_markdown(answer, lang)}' for question, answer in d['faq']['items']),
                       ' · '.join(links)])
    return '\n\n'.join(blocks)


def new_resources():
    pricing = ['Official website: ' + md_link(BASE + '/', BASE + '/'), 'Pricing pages:\n\n' +
               '\n'.join('- ' + md_link(BASE + path(lang, 'cennik/'), BASE + path(lang, 'cennik/')) for lang in LANGUAGES),
               'Currency: PLN']
    service_data = list(services())
    for lang, language, prefix, note in (
        ('pl', 'Polish', 'od', 'Podane ceny są cenami początkowymi. Ostateczna wycena zależy od stanu samochodu, charakteru uszkodzenia i zakresu prac.'),
        ('en', 'English', 'from', PUBLIC['en']['pricing']['note']),
        ('ru', 'Russian', 'от', 'Указанные цены являются начальными. Окончательная стоимость зависит от состояния автомобиля, характера повреждения и объёма работ.'),
    ):
        pricing.extend([f'## {language}', '\n'.join(f'- {s["name_"+lang]}: {prefix} {s["price_from"]} PLN.' for s in service_data), note])
        if PUBLIC[lang]['pricing'].get('estimate_article'):
            pricing.append(article_markdown(PUBLIC[lang]['pricing']['estimate_article'], lang))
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
    blog.append('Autor: ' + md_link(AUTHOR['name'], BASE + PROFILE_PATHS['pl']) + ' — ' + AUTHOR['pl'] +
                ' / ' + md_link(AUTHOR['ru'], BASE + PROFILE_PATHS['ru']) + ', Gloss Garage.')
    for article in sorted(ARTICLES.values(), key=lambda row: row['published'], reverse=True):
        facts = article_facts(article)
        for lang, href in article_routes(article).items():
            data = article[lang]
            canonical = BASE + href
            md_url = canonical + 'index.md'
            blog.extend([f'## {data["h1"]}', data.get('card_description', data['description']), f'{article["published"]} · ' + md_link('HTML', canonical) + ' · ' + md_link('Markdown', md_url)])
            if lang == 'en':
                continue  # English Markdown is derived directly from the rendered HTML.
            article_body = article_markdown(data['body'], lang)
            if '{{repair_examples}}' in article_body:
                display_rows = ([md_link(name, url), duration, price] for name, url, duration, price in repair_rows(article, lang))
                article_body = article_body.replace('{{repair_examples}}', table(data['table_headings'], display_rows))
            if '{{comparison_stats}}' in article_body:
                article_body = article_body.replace('{{comparison_stats}}', table(
                    ['Wskaźnik', 'Wartość'] if lang == 'pl' else ['Показатель', 'Значение'],
                    ([label, value] for label, value in data['comparison_stats'])))
            article_body = re.sub(r'\{\{caption:(.*?)\}\}', r'**\1**', article_body)
            if data.get('sources'):
                sources_md = '\n\n## ' + ('Źródła i założenia porównania' if lang == 'pl' else 'Источники и допущения сравнения') + '\n\n'
                sources_md += '\n\n'.join(f'- [{item["title"]}]({item["url"]}) — {item["note"]}' for item in data['sources'])
                article_body += sources_md
            cover = f'![{data["alt"]}]({BASE}{article["images"][-1]["file"]})' if article.get('images') else ''
            profile_link = md_link(AUTHOR['name'], BASE + PROFILE_PATHS[lang])
            metadata = (f'{md_link("HTML", canonical)}\n\n`{canonical}#article` · `{AUTHOR_ID}` · `{BUSINESS_ID}` · '
                        f'`{pdr_service_id(lang)}`\n\n{profile_link} — {data.get("author_role", AUTHOR[lang])} | Gloss Garage\n\n'
                        f'{data["date"]} ({article["published"]})')
            cta_title, cta_text, cta, *extra = data['cta']
            closing = [f'## {cta_title}', article_markdown(cta_text, lang)]
            if data.get('cta_buttons'):
                targets = {'whatsapp': WHATSAPP, 'realizacje': BASE + path(lang, 'realizacje/'), 'cennik': BASE + path(lang, 'cennik/')}
                closing.extend(md_link(button['label'], targets[button['target']]) for button in data['cta_buttons'])
            else:
                closing.append(md_link(cta, WHATSAPP))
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
        if 'actual_case_count' in facts:
            blog.extend(['### Structured comparative facts', '\n'.join(f'- {key}: {value}' for key, value in facts.items())])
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


def repair_result(row, lang):
    if row.get('repairResult'):
        return row['repairResult'].get(lang) or (row[lang]['sections'][0][1] if lang == 'en' else None)
    return next((text.split('\n\n', 1)[0].strip() for title, text in row[lang]['sections']
                 if title.startswith(('Efekt', 'Rezultat', 'Результат', 'Zakres wykonanych prac', 'Выполненные работы'))), None)


def photo_phase(caption):
    caption = caption.lower()
    if caption == 'przed' or caption.startswith('przed ·') or ' przed naprawą' in caption:
        return 'before'
    if caption == 'po' or caption.startswith('po ·') or ' po naprawie' in caption:
        return 'after'
    return None


def catalog(pages, business, company, resources):
    image_rows = json.loads((ROOT / 'docs/image-audit.json').read_text())
    realizations = []
    for slug, row in CASES.items():
        if not row.get('publicationDate'):
            continue
        vehicle_parts = row['car'].split(' ', 1)
        make, model = vehicle_parts[0], vehicle_parts[1] if len(vehicle_parts) > 1 else None
        images = []
        for image in image_rows:
            if image['slug'] != slug:
                continue
            full = image['variants'][-1]
            index = image['number'] - 1
            photo = {'url': BASE + '/' + full['file'], 'width': full['width'], 'height': full['height'],
                     'alt': {lang: row[lang]['alts'][index] for lang in LANGUAGES}}
            phase = photo_phase(row['pl'].get('captions', row['pl']['alts'])[index])
            if phase:
                photo['phase'] = phase
            images.append(photo)
        prices = row.get('repairCostPLN')
        results = {}
        localized = {}
        for lang in LANGUAGES:
            data = row[lang]
            localized[lang] = {'title': data['h1'], 'damage_description': data['damage']}
            result = repair_result(row, lang)
            if result:
                results[lang] = result
        urls = {lang: BASE + CASE_ROUTES[slug][lang] for lang in LANGUAGES}
        realizations.append({'id': slug, 'vehicle_make': make, 'vehicle_model': model, 'vehicle_name': row['car'],
                             'schema_id': {lang: url + '#article' for lang, url in urls.items()},
                             'service': 'pdr', 'author': row.get('author'), 'damage_location': row.get('damageLocation'),
                             'damage_description': {lang: row[lang]['damage'] for lang in LANGUAGES},
                             'repair_method': 'Paintless Dent Repair', 'repair_result': results or None,
                             'repair_duration_minutes': row.get('repairDurationMinutes'), 'repair_price': prices,
                             'currency': 'PLN' if prices is not None else None, 'city': row.get('repairCity'),
                             'publication_date': row['publicationDate'], 'technician_id': AUTHOR_KEY,
                             'images': images, 'localized_content': localized, 'url_pl': urls['pl'], 'url_ru': urls['ru'], 'url_en': urls['en'],
                             'markdown_urls': {lang: url + 'index.md' for lang, url in urls.items()}})
        for source,target in (('damageCount','damage_count'),('complexity','complexity'),('damage','damage'),('result','result'),('repairAddress','repair_address'),('repairDurationISO8601','repair_duration_iso8601')):
            if row.get(source) is not None:
                realizations[-1][target]=row[source]
        for source,target in (('damagedPart','damaged_part'),('repairArea','location'),('paintingRequired','painting_required'),('status','status')):
            if source in row:
                realizations[-1][target]=row[source]
    articles = []
    for key, article in ARTICLES.items():
        urls = {lang: BASE + href for lang, href in article_routes(article).items()}
        articles.append({'id': key, 'title_pl': article['pl']['h1'], 'title_ru': article['ru']['h1'], 'title_en': article['en']['h1'],
                         'schema_id': {lang: url + '#article' for lang, url in urls.items()},
                         'summary_pl': article['pl']['description'], 'summary_ru': article['ru']['description'], 'summary_en': article['en']['description'],
                         'url_pl': urls['pl'], 'url_ru': urls['ru'], 'url_en': urls['en'], 'author_id': AUTHOR_KEY,
                         'date_published': article['published'], 'date_modified': article['modified'],
                         'topic': article.get('topic', 'Paintless Dent Repair pricing'), 'key_facts': article_facts(article),
                         'related_realization_ids': [slug for slug in article['examples'] if slug in CASES and CASES[slug].get('publicationDate')],
                         'related_service_ids': ['pdr'], 'markdown_urls': {lang: url + 'index.md' for lang, url in urls.items()}})
        if article.get('catalog_metadata'):
            articles[-1].update(article['catalog_metadata'])
    service_data = list(services())
    return {
        'schema_version': '1.0', 'updated_at': PUBLIC['updated'], 'website': BASE + '/', 'languages': list(LANGUAGES),
        'business': {'id': business['@id'], 'name': business['name'], 'legal_name': company[0],
                     'address': {key: value for key, value in business['address'].items() if key != '@type'},
                     **({'geo': {key: value for key, value in business['geo'].items() if key != '@type'}}
                        if business.get('geo') else {}),
                     'logo': business['logo'],
                     'telephone': business['telephone'],
                     **({'email': business['email']} if business.get('email') else {}),
                     'service_area': business['areaServed'],
                     'social_links': business['sameAs'], 'identifiers': {'NIP': company[1], 'REGON': company[2]},
                     'url': business['url']},
        'services': service_data,
        'pricing': {'currency': 'PLN', 'urls': {lang: BASE + path(lang, 'cennik/') for lang in LANGUAGES},
                    'services': [s['id'] for s in service_data], 'completed_repair_prices': 'realizations[].repair_price'},
        'pages': [{'url': page['url'], 'language': page['lang'], 'title': page['title'],
                   **({'type': 'AboutPage', 'schema_id': page['url'] + '#webpage', 'author_id': AUTHOR_KEY,
                       'publication_date': PROFILE['published']}
                      if page['url'] == BASE + PROFILE_PATHS[page['lang']] else {})} for page in pages],
        'realizations': realizations, 'articles': articles,
        'authors': [{'id': AUTHOR_KEY, 'schema_id': AUTHOR_ID, 'name': AUTHOR['name'], 'role_pl': AUTHOR['pl'],
                     'role_ru': AUTHOR['ru'], 'role_en': AUTHOR['en'], 'organization': business['name'], 'business_id': business['@id'],
                     'professional_activity_since': PROFILE['since'],
                     'location': {'street_address': business['address']['streetAddress'],
                                  'locality': business['address']['addressLocality'],
                                  'nearby_city': PROFILE['city'], 'country': PROFILE['country']},
                     'specialization': 'Paintless Dent Repair', 'profile_image': BASE + PORTRAIT['file'],
                     'url_pl': BASE + PROFILE_PATHS['pl'], 'url_ru': BASE + PROFILE_PATHS['ru'], 'url_en': BASE + PROFILE_PATHS['en'],
                     'equipment': PROFILE['equipment'], 'equipment_brands': PROFILE['brands'],
                     'professional_pdr_lamp_count': PROFILE['lamp_count'], 'related_service_ids': ['pdr'],
                     'related_realization_ids': [row['id'] for row in realizations if CASES[row['id']].get('author') == AUTHOR['name']],
                     'related_article_ids': [row['id'] for row in articles if ARTICLES[row['id']].get('author', AUTHOR['name']) == AUTHOR['name']]}],
        'ai_resources': [{'title': title, 'url': BASE + '/' + resource, 'canonical_source': canonical}
                         for resource, (title, canonical) in resources.items()] +
                        [{'url': BASE + '/llms.txt'}, {'url': BASE + '/llms-full.txt'}, {'url': BASE + '/ai-catalog.json'}],
    }
