(() => {
  const id = "G-GPXSKXM487";
  const storageKey = "gg-analytics-choice";
  const ru = document.documentElement.lang === "ru";
  let choice;
  let loaded = false;
  try { choice = localStorage.getItem(storageKey); } catch {}

  // Consent Mode defaults are queued locally; no Google request occurs until opt-in.
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag("consent", "default", {
    analytics_storage: "denied", ad_storage: "denied",
    ad_user_data: "denied", ad_personalization: "denied"
  });
  window["ga-disable-" + id] = true;

  function enableAnalytics() {
    window["ga-disable-" + id] = false;
    gtag("consent", "update", {
      analytics_storage: "granted", ad_storage: "denied",
      ad_user_data: "denied", ad_personalization: "denied"
    });
    if (loaded) return;
    loaded = true;
    gtag("js", new Date());
    gtag("config", id, { allow_google_signals: false, allow_ad_personalization_signals: false });
    const script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + id;
    document.head.append(script);
  }
  if (choice === "allow") enableAnalytics();

  // Match the existing opt-in and stop sending immediately after opt-out.
  function trackContactEvent(eventName) {
    if (choice !== "allow" || !loaded) return;
    try {
      gtag("event", eventName, { send_to: id });
    } catch {
      // Analytics must not interfere with contacting the workshop.
    }
  }

  window.ggTrackLead = () => trackContactEvent("generate_lead");
  document.addEventListener("click", event => {
    const link = event.target?.closest?.("a[href]");
    if (!link) return;
    if (link.protocol === "tel:") trackContactEvent("phone_click");
    else if (link.protocol === "https:" &&
      (link.hostname === "wa.me" || link.hostname === "api.whatsapp.com")) {
      trackContactEvent("whatsapp_click");
    }
  });

  const panel = document.createElement("aside");
  panel.className = "analytics-consent";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-labelledby", "analytics-choice-title");
  panel.hidden = true;
  panel.innerHTML = document.documentElement.lang === "en"
    ? '<div><strong id="analytics-choice-title">Privacy and cookies</strong><p>The website uses essential technical mechanisms and, with your consent, Google Analytics and analytics cookies. Data submitted through the contact form are used to handle enquiries. We do not use contact details for marketing without separate consent.</p><a href="/en/privacy-policy/">Privacy and cookie policy</a></div><div class="analytics-consent__actions"><button type="button" class="btn btn--black" data-choice="deny">Decline</button><button type="button" class="btn btn--black" data-choice="allow">Allow analytics</button></div>'
    : ru
    ? '<div><strong id="analytics-choice-title">Конфиденциальность и файлы cookies</strong><p>Сайт использует необходимые технические механизмы, а с вашего согласия — Google Analytics и аналитические файлы cookies. Данные, отправленные через контактную форму, используются для обработки запросов. Мы не используем контактные данные в маркетинговых целях без отдельного согласия.</p><a href="/ru/polityka-prywatnosci/">Политика конфиденциальности и cookies</a></div><div class="analytics-consent__actions"><button type="button" class="btn btn--black" data-choice="deny">Отклонить</button><button type="button" class="btn btn--black" data-choice="allow">Разрешить аналитику</button></div>'
    : '<div><strong id="analytics-choice-title">Prywatność i pliki cookies</strong><p>Serwis korzysta z niezbędnych mechanizmów technicznych oraz, za Twoją zgodą, z Google Analytics i analitycznych plików cookies. Dane przesłane za pomocą formularza kontaktowego wykorzystujemy do obsługi zapytań. Nie wykorzystujemy danych kontaktowych do celów marketingowych bez odrębnej zgody.</p><a href="/polityka-prywatnosci/">Polityka prywatności i cookies</a></div><div class="analytics-consent__actions"><button type="button" class="btn btn--black" data-choice="deny">Odrzuć</button><button type="button" class="btn btn--black" data-choice="allow">Akceptuj analitykę</button></div>';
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
    if (choice === "allow") enableAnalytics();
    else {
      window["ga-disable-" + id] = true;
      gtag("consent", "update", { analytics_storage: "denied", ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied" });
      for (const item of document.cookie.split(";")) {
        const name = item.split("=")[0].trim();
        if (!/^_ga(?:_|$)/.test(name)) continue;
        document.cookie = `${name}=; Max-Age=0; Path=/`;
        document.cookie = `${name}=; Max-Age=0; Path=/; Domain=gg-pdr.pl`;
      }
    }
    panel.hidden = true;
    if (settings) settings.focus();
  });
  if (!choice) panel.hidden = false;
})();
