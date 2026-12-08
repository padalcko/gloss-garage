"""Static OpenStreetMap preview with an explicit Google Maps activation."""
from html import escape

ADDRESS_QUERY = 'ul.%20Szkolna%2055%2C%2055-010%20Radwanice%2C%20Polska'
DIRECTIONS_URL = f'https://www.google.com/maps/dir/?api=1&destination={ADDRESS_QUERY}'
CONTACT_EMBED = f'https://www.google.com/maps?q={ADDRESS_QUERY}&output=embed'
HOME_EMBED = 'https://www.google.com/maps?q=Radwanice%20Szkolna%2055&output=embed'
HOME_TITLE = {
    'pl': 'Gloss Garage — Radwanice, ul. Szkolna 55',
    'ru': 'Gloss Garage — Радванице, ul. Szkolna 55',
}
COPY = {
    'pl': {
        'alt': 'Mapa lokalizacji Gloss Garage, ul. Szkolna 55, Radwanice koło Wrocławia.',
        'open': 'Otwórz interaktywną mapę',
        'notice': 'Otwarcie interaktywnej mapy powoduje połączenie z serwerami Google.',
        'directions': 'Wyznacz trasę',
    },
    'ru': {
        'alt': 'Карта расположения Gloss Garage, ul. Szkolna 55, Радванице возле Вроцлава.',
        'open': 'Открыть интерактивную карту',
        'notice': 'При открытии интерактивной карты устанавливается соединение с серверами Google.',
        'directions': 'Построить маршрут',
    },
}


def render_location_map(lang, embed_url, title, *, show_directions=False):
    copy = COPY[lang]
    directions = (
        f'\n          <a class="location-map__directions" href="{escape(DIRECTIONS_URL)}" target="_blank" rel="noopener noreferrer">{copy["directions"]}</a>'
        if show_directions else ''
    )
    return f'''<div class="location-map">
          <div class="location-map__preview" data-map-preview>
            <img class="location-map__image" src="/images/gloss-garage-location-map.svg" width="960" height="640" loading="eager" alt="{copy["alt"]}">
            <a class="location-map__credit" href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>
            <div class="location-map__card">
              <strong>Gloss Garage</strong>
              <p>ul. Szkolna 55, Radwanice</p>
              <p class="location-map__notice" id="location-map-notice">{copy["notice"]}</p>
              <button class="btn btn--black location-map__open" type="button" aria-describedby="location-map-notice" data-load-map>{copy["open"]}</button>
            </div>
          </div>
          <iframe hidden data-map-src="{escape(embed_url)}" width="960" height="640" loading="eager" title="{escape(title)}"></iframe>{directions}
        </div>'''
