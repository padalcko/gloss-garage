(() => {
  const section = document.querySelector('.gg-reviews');
  if (!section) return;

  const track = section.querySelector('.gg-reviews-track');
  const cards = [...track.querySelectorAll('.gg-review')];
  const previous = section.querySelector('[data-review-prev]');
  const next = section.querySelector('[data-review-next]');
  const indicators = section.querySelector('[data-review-indicators]');
  const dialog = section.querySelector('#review-dialog');
  const dialogTitle = section.querySelector('#review-dialog-title');
  const dialogText = section.querySelector('#review-dialog-text');
  const isRussian = document.documentElement.lang === 'ru';
  let pageSize = 1;
  let currentPage = 0;
  let frame = 0;

  const update = () => {
    const first = cards.findIndex((card) => card.offsetLeft >= track.scrollLeft + track.offsetLeft - 2);
    const step = cards[1] ? cards[1].offsetLeft - cards[0].offsetLeft : cards[0].offsetWidth;
    pageSize = Math.max(1, Math.round(track.clientWidth / step));
    const firstIndex = Math.max(0, first < 0 ? cards.length - pageSize : first);
    const pageCount = Math.ceil(cards.length / pageSize);
    currentPage = Math.min(pageCount - 1, Math.floor((firstIndex + 0.5) / pageSize));
    indicators.replaceChildren();
    for (let page = 0; page < pageCount; page += 1) {
      const dot = document.createElement('button');
      dot.type = 'button';
      dot.setAttribute('aria-label', document.documentElement.lang === 'en' ? `Page ${page + 1} of ${pageCount}` : isRussian
        ? `Позиция ${page + 1} из ${pageCount}`
        : `Pozycja ${page + 1} z ${pageCount}`);
      dot.setAttribute('aria-current', page === currentPage ? 'true' : 'false');
      dot.addEventListener('click', () => {
        const card = cards[Math.min(page * pageSize, cards.length - 1)];
        track.scrollTo({ left: card.offsetLeft - track.offsetLeft, behavior: motion() });
      });
      indicators.append(dot);
    }
    previous.disabled = currentPage === 0;
    next.disabled = currentPage >= pageCount - 1;
  };

  function motion() {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
  }

  const go = (direction) => {
    const destinationPage = Math.max(0, Math.min(currentPage + direction, Math.ceil(cards.length / pageSize) - 1));
    const card = cards[Math.min(destinationPage * pageSize, cards.length - 1)];
    track.scrollTo({ left: card.offsetLeft - track.offsetLeft, behavior: motion() });
  };

  previous.addEventListener('click', () => go(-1));
  next.addEventListener('click', () => go(1));
  track.addEventListener('scroll', () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(update);
  }, { passive: true });
  track.addEventListener('keydown', (event) => {
    if (event.target !== track) return;
    if (event.key === 'ArrowRight') { event.preventDefault(); go(1); }
    if (event.key === 'ArrowLeft') { event.preventDefault(); go(-1); }
    if (event.key === 'Home') { event.preventDefault(); track.scrollTo({ left: 0, behavior: motion() }); }
    if (event.key === 'End') { event.preventDefault(); track.scrollTo({ left: track.scrollWidth, behavior: motion() }); }
  });
  window.addEventListener('resize', update, { passive: true });

  section.addEventListener('click', (event) => {
    const trigger = event.target.closest('[data-review-more]');
    if (!trigger) return;
    const card = trigger.closest('.gg-review');
    dialogTitle.textContent = card.querySelector('strong').textContent;
    dialogText.textContent = card.querySelector('blockquote').textContent;
    if (typeof dialog.showModal === 'function') dialog.showModal();
  });
  section.querySelector('[data-review-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) dialog.close();
  });

  update();
})();
