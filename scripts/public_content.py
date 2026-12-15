"""Pricing and blog data shared by HTML, Markdown and AI output."""
import json
import re
from shared_chrome import BASE, ROOT, path, LANGUAGES

PUBLIC = json.loads((ROOT / 'scripts/public-content.json').read_text())
CASES = json.loads((ROOT / 'scripts/cases-content.json').read_text())
ARTICLES = PUBLIC['articles']
ARTICLE_LINK = re.compile(r'\[([^\[\]]+)\]\(@(article|case|page):([^()]+)\)')
FAQ_TITLES = {'pl': 'Najczęściej zadawane pytania', 'ru': 'Часто задаваемые вопросы', 'en': 'Frequently asked questions'}
CASE_ROUTES = {
    slug: {lang: path(lang, f'realizacje/{slug}/') for lang in LANGUAGES}
    for slug in CASES
}


def article_routes(article):
    return {lang: path(lang, f'blog/{article[lang]["slug"]}/') for lang in LANGUAGES}


def article_link_url(kind, target, lang):
    if kind == 'article':
        return article_routes(ARTICLES[target])[lang]
    if kind == 'case':
        return CASE_ROUTES[target][lang]
    return path(lang, target)


def article_inline(text, lang, render_link, plain=str):
    """Resolve article and case references without storing duplicate localized URLs."""
    pieces = ARTICLE_LINK.split(text)
    output = []
    for index in range(0, len(pieces) - 1, 4):
        prefix, label, kind, target = pieces[index:index + 4]
        output.extend((plain(prefix), render_link(label, article_link_url(kind, target, lang))))
    output.append(plain(pieces[-1]))
    return ''.join(output)


def minutes_label(minutes, lang):
    hours, remain = divmod(minutes, 60)
    if lang == 'en': return f'{minutes} minutes' if remain else f'{hours} hour' + ('s' if hours != 1 else '')
    if remain:
        return f'{minutes} ' + ('minut' if lang == 'pl' else 'минут')
    suffix = ('godzina' if hours == 1 else 'godziny' if 2 <= hours <= 4 else 'godzin') if lang == 'pl' else (
        'час' if hours == 1 else 'часа' if 2 <= hours <= 4 else 'часов'
    )
    return f'{hours} {suffix}'


def repair_rows(article, lang):
    names = article[lang]['table_names']
    for slug, name in zip(article['examples'], names, strict=True):
        row = CASES.get(slug)
        if row and row.get('repairCostPLN') is not None and row.get('repairDurationMinutes') is not None:
            url = BASE + CASE_ROUTES[slug][lang] if row.get('publicationDate') else None
            yield name, url, minutes_label(row['repairDurationMinutes'], lang), f'{row["repairCostPLN"]} ' + ('PLN' if lang == 'en' else 'zł')


def sections(article, lang):
    return article[lang]['body'].split('\n\n')


def faq(article, lang):
    blocks = sections(article, lang)
    heading = '## ' + FAQ_TITLES[lang]
    if heading not in blocks:
        return []
    start = blocks.index(heading) + 1
    end = next((index for index in range(start, len(blocks)) if blocks[index].startswith('## ')), len(blocks))
    return [(blocks[index][4:], blocks[index + 1]) for index in range(start, end)
            if blocks[index].startswith('### ')]
