const WEBHOOK_URL = "https://padalko.app.n8n.cloud/webhook/gloss-garage";

const leadForm = document.getElementById("leadForm");
const formStatus = document.getElementById("formStatus");

const pageLanguage = document.documentElement.lang || "pl";

const formMessages = {
  pl: {
    sending: "Wysyłamy zgłoszenie...",
    success: "Dziękujemy! Wkrótce się z Tobą skontaktujemy.",
    error: "Błąd wysyłki. Napisz do nas na WhatsApp."
  },

  en: {
    sending: 'Sending your request...',
    success: 'Thank you! We will contact you shortly.',
    error: 'Could not send your request. Please contact us via WhatsApp.'
  },
  ru: {
    sending: "Отправляем заявку...",
    success: "Спасибо! В ближайшее время мы с вами свяжемся.",
    error: "Ошибка отправки. Напишите нам в WhatsApp."
  }
};

const messages = formMessages[pageLanguage] || formMessages.pl;


if (leadForm && formStatus) {

  leadForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const formData = new FormData(leadForm);

    const leadData = {
      name: formData.get("name"),
      phone: formData.get("phone"),
      email: formData.get("email"),
      message: formData.get("message"),

      language: pageLanguage,

      source: "Gloss Garage Landing",
      page: window.location.href,
      createdAt: new Date().toISOString()
    };


    formStatus.textContent = messages.sending;


    try {

      const response = await fetch(WEBHOOK_URL, {
        method: "POST",

        headers: {
          "Content-Type": "application/json"
        },

        body: JSON.stringify(leadData)
      });


      if (!response.ok) {
        throw new Error("Webhook error");
      }


      formStatus.textContent = messages.success;

      leadForm.reset();
      window.ggTrackLead?.();


    } catch (error) {

      console.error(error);

      formStatus.textContent = messages.error;

    }

  });

}

const mapsConsentKey = "gg-google-maps-choice";
document.querySelectorAll(".location-map").forEach(map => {
  const preview = map.querySelector("[data-map-preview]");
  const frame = map.querySelector("iframe[data-map-src]");
  const status = map.querySelector("[data-map-status]");
  const choices = map.querySelector("[data-map-choices]");
  const change = map.querySelector("[data-map-reopen]");
  const manage = map.querySelector("[data-map-manage]");
  if (!preview || !frame || !status || !choices || !change || !manage) return;

  const loadMap = () => {
    frame.src = frame.dataset.mapSrc;
    frame.hidden = false;
    preview.hidden = true;
    manage.hidden = false;
  };
  const showChoices = () => {
    frame.removeAttribute("src");
    frame.hidden = true;
    manage.hidden = true;
    preview.hidden = false;
    status.textContent = status.dataset.mapNotice;
    choices.hidden = false;
    change.hidden = true;
  };
  const denyMap = () => {
    try { localStorage.setItem(mapsConsentKey, "deny"); } catch {}
    frame.removeAttribute("src");
    frame.hidden = true;
    manage.hidden = true;
    preview.hidden = false;
    status.textContent = status.dataset.mapDenied;
    choices.hidden = true;
    change.hidden = false;
  };

  let choice = null;
  try { choice = localStorage.getItem(mapsConsentKey); } catch {}
  if (choice === "allow") {
    loadMap();
  } else if (choice === "deny") {
    status.textContent = status.dataset.mapDenied;
    choices.hidden = true;
    change.hidden = false;
  }

  map.addEventListener("click", event => {
    const button = event.target.closest("[data-map-choice]");
    if (button) {
      if (button.dataset.mapChoice === "allow") {
        try { localStorage.setItem(mapsConsentKey, "allow"); } catch {}
        loadMap();
      } else {
        denyMap();
      }
      return;
    }
    if (event.target.closest("[data-map-reopen]")) {
      showChoices();
      return;
    }
    if (event.target.closest("[data-map-manage]")) showChoices();
  });
});
