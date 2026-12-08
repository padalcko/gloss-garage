(() => {
  const id = "G-GPXSKXM487";
  const storageKey = "gg-analytics-choice";
  const ru = document.documentElement.lang === "ru";
  let choice;
  let loaded = false;
  try { choice = localStorage.getItem(storageKey); } catch {}
  window["ga-disable-" + id] = choice !== "allow";

  function enableAnalytics() {
    window["ga-disable-" + id] = false;
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    function gtag() { window.dataLayer.push(arguments); }
    gtag("js", new Date());
    gtag("config", id);
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.append(script);
  }

  if (choice === "allow") enableAnalytics();
  const panel = document.createElement("aside");
  panel.className = "analytics-consent";
  panel.setAttribute("aria-labelledby", "analytics-choice-title");
  panel.hidden = true;
  panel.innerHTML = ru
    ? '<div><strong id="analytics-choice-title">Настройки аналитики</strong><p>Google Analytics использует необязательные cookies для статистики посещений. Вы можете изменить выбор внизу любой страницы, в разделе «Настройки аналитики».</p></div><div class="analytics-consent__actions"><button type="button" class="btn btn--outline" data-choice="deny">Отклонить</button><button type="button" class="btn btn--black" data-choice="allow">Разрешить аналитику</button></div>'
    : '<div><strong id="analytics-choice-title">Ustawienia analityki</strong><p>Google Analytics używa opcjonalnych plików cookie do statystyk odwiedzin. Możesz zmienić wybór w stopce, w ustawieniach analityki.</p></div><div class="analytics-consent__actions"><button type="button" class="btn btn--outline" data-choice="deny">Odrzuć</button><button type="button" class="btn btn--black" data-choice="allow">Zezwól na analitykę</button></div>';
  document.body.append(panel);
  const settings = document.querySelector("[data-analytics-settings]");
  if (settings) {
    settings.hidden = false;
    settings.addEventListener("click", () => {
      panel.hidden = false;
      panel.querySelector("button").focus();
    });
  }
  panel.addEventListener("click", event => {
    const button = event.target.closest("[data-choice]");
    if (!button) return;
    choice = button.dataset.choice;
    try { localStorage.setItem(storageKey, choice); } catch {}
    if (choice === "allow") {
      enableAnalytics();
    } else {
      window["ga-disable-" + id] = true;
      for (const cookie of document.cookie.split(";")) {
        const name = cookie.split("=")[0].trim();
        if (!/^_ga(?:_|$)/.test(name)) continue;
        document.cookie = name + "=; Max-Age=0; Path=/";
        document.cookie = name + "=; Max-Age=0; Path=/; Domain=gg-pdr.pl";
      }
    }
    const restoreFocus = panel.contains(document.activeElement);
    panel.hidden = true;
    if (restoreFocus && settings) settings.focus();
  });
  if (!choice) panel.hidden = false;
})();
