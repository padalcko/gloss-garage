const siteHeader = document.querySelector(".header");
if (siteHeader) {
  const button = siteHeader.querySelector(".header__toggle");
  const navigation = siteHeader.querySelector(".header__nav");
  const languages = siteHeader.querySelector(".header__languages");
  const summary = languages.querySelector("summary");

  function setMenu(open) {
    button.setAttribute("aria-expanded", String(open));
  }

  button.addEventListener("click", () => {
    const open = button.getAttribute("aria-expanded") === "false";
    if (open) languages.open = false;
    setMenu(open);
    if (open) navigation.querySelector("a").focus();
  });
  languages.addEventListener("toggle", () => {
    if (languages.open) setMenu(false);
  });
  navigation.addEventListener("click", event => {
    if (event.target.closest("a")) setMenu(false);
  });
  document.addEventListener("click", event => {
    if (!languages.contains(event.target)) languages.open = false;
    if (!siteHeader.contains(event.target)) setMenu(false);
  });
  document.addEventListener("keydown", event => {
    if (event.key !== "Escape") return;
    if (languages.open) {
      languages.open = false;
      summary.focus();
    } else if (button.getAttribute("aria-expanded") === "true") {
      setMenu(false);
      button.focus();
    }
  });
  matchMedia("(min-width: 981px)").addEventListener("change", () => {
    setMenu(false);
    languages.open = false;
  });
}
