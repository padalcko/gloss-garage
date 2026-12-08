"""One bilingual Gloss Garage author identity and portrait."""
import json
from html import escape

from shared_chrome import AUTHOR, AUTHOR_ID, BASE, LANGUAGES, ROOT, path

PROFILE = json.loads((ROOT / 'scripts/about-content.json').read_text())
PROFILE_PATHS = {lang: path(lang, 'o-nas/') for lang in LANGUAGES}
PORTRAIT = PROFILE['images'][-1]


def author_person(lang, full=False):
    person = {
        '@type': 'Person', '@id': AUTHOR_ID, 'name': AUTHOR['name'],
        'jobTitle': AUTHOR[lang], 'image': BASE + PORTRAIT['file'],
        'url': BASE + PROFILE_PATHS[lang], 'worksFor': {'@id': BASE + '/#business'},
    }
    if full:
        person.update(description=PROFILE[lang]['person_description'], knowsAbout=PROFILE['knows_about'])
    return person


def author_name(lang):
    return f'<a class="author-profile__link" href="{PROFILE_PATHS[lang]}">{escape(AUTHOR["name"])}</a>'


def author_avatar(lang):
    avatar = PROFILE['avatar']
    return (f'<img class="author-profile__avatar" src="{avatar["file"]}" width="56" height="56" '
            f'alt="{escape(AUTHOR["name"])}" loading="lazy" decoding="async">')
