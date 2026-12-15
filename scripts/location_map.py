"""Consent-aware Google Maps embeds and the current workshop address."""
from html import escape

ADDRESS = 'ul. Szkolna 40, 55-010 Radwanice, Polska'
ADDRESS_QUERY = 'ul.%20Szkolna%2040%2C%2055-010%20Radwanice%2C%20Polska'
DIRECTIONS_URL = f'https://www.google.com/maps/dir/?api=1&destination={ADDRESS_QUERY}'
MAP_QUERY = 'https://maps.google.com/maps?q=' + ADDRESS_QUERY + '&t=&z=16&ie=UTF8&iwloc=&output=embed'
CONTACT_EMBED = MAP_QUERY
HOME_EMBED = MAP_QUERY
HOME_TITLE = {
    'pl': 'Gloss Garage — ul. Szkolna 40, Radwanice',
    'ru': 'Gloss Garage — ul. Szkolna 40, Радванице',
}
COPY = {
    'pl': {
        'address': ADDRESS,
        'notice': 'Mapa Google ładuje się dopiero po osobnej zgodzie. Wybór możesz później zmienić.',
        'allow': 'Zezwól na Google Maps i wyświetl mapę',
        'deny': 'Odrzuć Google Maps',
        'denied': 'Google Maps nie są ładowane zgodnie z Twoim wyborem.',
        'manage': 'Zmień zgodę na mapę',
        'choices': 'Zgoda na Google Maps',
        'directions': 'Wyznacz trasę',
    },
    'ru': {
        'address': ADDRESS,
        'notice': 'Google Maps загружается только после отдельного согласия. Выбор можно изменить позже.',
        'allow': 'Разрешить Google Maps и показать карту',
        'deny': 'Отклонить Google Maps',
        'denied': 'Google Maps не загружается в соответствии с вашим выбором.',
        'manage': 'Изменить согласие на карту',
        'choices': 'Согласие на Google Maps',
        'directions': 'Построить маршрут',
    },
}


HOME_TITLE['en'] = 'Gloss Garage — ul. Szkolna 40, Radwanice'
COPY['en'] = dict(address='ul. Szkolna 40, 55-010 Radwanice, Poland',notice='Google Maps loads only after separate consent. You can change your choice later.',allow='Allow Google Maps and show map',deny='Decline Google Maps',denied='Google Maps is not loaded according to your choice.',manage='Change map consent',choices='Google Maps consent',directions='Get directions')

def render_location_map(lang, embed_url, title, *, show_directions=False):
    copy = COPY[lang]
    directions = (
        f'<a class="location-map__directions" href="{escape(DIRECTIONS_URL)}" target="_blank" rel="noopener noreferrer">{copy["directions"]}</a>'
        if show_directions else ''
    )
    return f'''<div class="location-map">
          <div class="location-map__preview" data-map-preview>
            <div class="location-map__card">
              <strong>Gloss Garage</strong>
              <p>{copy["address"]}</p>
              <p class="location-map__notice" data-map-status data-map-notice="{escape(copy["notice"])}" data-map-denied="{escape(copy["denied"])}" aria-live="polite">{copy["notice"]}</p>
              <div class="location-map__choices" data-map-choices role="group" aria-label="{copy["choices"]}">
                <button class="btn btn--black location-map__open" type="button" data-map-choice="allow">{copy["allow"]}</button>
                <button class="location-map__deny" type="button" data-map-choice="deny">{copy["deny"]}</button>
              </div>
              <button class="location-map__manage" type="button" data-map-reopen hidden>{copy["manage"]}</button>
            </div>
          </div>
          <iframe hidden data-map-src="{escape(embed_url)}" width="960" height="640" loading="lazy" title="{escape(title)}"></iframe>
          <button class="location-map__map-settings" type="button" data-map-manage hidden>{copy["manage"]}</button>{directions}
        </div>'''
