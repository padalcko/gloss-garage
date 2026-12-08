"""Pricing and blog data shared by HTML, Markdown and AI output."""
import json
from shared_chrome import BASE, ROOT, path

PUBLIC = json.loads((ROOT / 'scripts/public-content.json').read_text())
CASES = json.loads((ROOT / 'scripts/cases-content.json').read_text())
ARTICLES = PUBLIC['articles']
CASE_ROUTES = {
    slug: {lang: path(lang, f'realizacje/{slug}/') for lang in ('pl', 'ru')}
    for slug in CASES
}


def article_routes(article):
    return {lang: path(lang, f'blog/{article[lang]["slug"]}/') for lang in ('pl', 'ru')}


def minutes_label(minutes, lang):
    hours, remain = divmod(minutes, 60)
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
            yield name, url, minutes_label(row['repairDurationMinutes'], lang), f'{row["repairCostPLN"]} zł'


def sections(article, lang):
    return article[lang]['body'].split('\n\n')


def faq(article, lang):
    blocks = sections(article, lang)
    return [(line[4:], blocks[i + 1]) for i, line in enumerate(blocks) if line.startswith('### ')]
