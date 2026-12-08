const menu = document.querySelector('.menu-toggle');
const navigation = document.querySelector('.header-navigation');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  navigation.classList.toggle('is-open', open);
}

menu.addEventListener('click', () => {
  setMenu(menu.getAttribute('aria-expanded') !== 'true');
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});

const filters = [...document.querySelectorAll('[data-filter]')];
const albums = [...document.querySelectorAll('[data-album]')];

if (filters.length) {
  function updateFilter() {
    const requested = location.hash.slice(1);
    const category = filters.some((filter) => filter.dataset.filter === requested) ? requested : 'all';
    filters.forEach((filter) => {
      filter.setAttribute('aria-current', String(filter.dataset.filter === category));
    });
    albums.forEach((album) => {
      album.hidden = category !== 'all' && album.dataset.category !== category;
    });
  }

  window.addEventListener('hashchange', updateFilter);
  updateFilter();
}

const gallery = document.querySelector('.lightbox');
if (gallery) {
  const image = gallery.querySelector('img');
  const caption = gallery.querySelector('[data-photo-title]');
  const detail = gallery.querySelector('[data-photo-detail]');
  const count = gallery.querySelector('.light-controls span');
  const previous = gallery.querySelector('[data-prev]');
  const next = gallery.querySelector('[data-next]');
  let photos = [];
  let activePhoto = 0;
  let trigger;

  function showPhoto(index) {
    activePhoto = Math.max(0, Math.min(photos.length - 1, index));
    image.src = photos[activePhoto];
    image.alt = caption.textContent;
    count.textContent = `${activePhoto + 1} / ${photos.length}`;
    previous.disabled = photos.length < 2;
    next.disabled = photos.length < 2;
  }

  albums.forEach((album) => {
    const link = album.querySelector('[data-gallery]');
    link.addEventListener('click', (event) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !gallery.showModal) return;
      event.preventDefault();
      trigger = link;
      caption.textContent = album.dataset.title;
      detail.textContent = album.dataset.detail;
      detail.hidden = !album.dataset.detail;
      photos = album.dataset.album.split(' ');
      showPhoto(0);
      gallery.showModal();
    });
  });

  function movePhoto(offset) {
    showPhoto((activePhoto + offset + photos.length) % photos.length);
  }

  previous.addEventListener('click', () => movePhoto(-1));
  next.addEventListener('click', () => movePhoto(1));
  gallery.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft') movePhoto(-1);
    if (event.key === 'ArrowRight') movePhoto(1);
  });
  gallery.addEventListener('click', (event) => {
    if (event.target === gallery) gallery.close();
  });
  gallery.addEventListener('close', () => trigger?.focus());
}

document.querySelectorAll('.enquiry').forEach((form) => {
  form.querySelectorAll('[data-depends]').forEach((field) => {
    const parent = form.elements.namedItem(field.dataset.depends);
    const control = field.querySelector('input, select');

    function updateControl() {
      const active = parent.value === 'yes';
      field.hidden = !active;
      control.disabled = !active;
    }

    parent.addEventListener('change', updateControl);
    updateControl();
  });

  const output = form.querySelector('.draft-output');
  const draft = output.querySelector('textarea');
  const status = output.querySelector('.copy-status');
  const mailDraft = output.querySelector('[data-open-draft]');

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const lines = [...form.querySelectorAll('[data-label]')]
      .filter((field) => !field.disabled && field.value.trim())
      .map((field) => {
        const value = field.tagName === 'SELECT' ? field.selectedOptions[0].textContent : field.value.trim();
        return `${field.dataset.label}: ${value}`;
      });
    draft.value = lines.join('\r\n');
    output.hidden = false;
    status.textContent = '';
    mailDraft.href = `mailto:info@balrock.ee?subject=${encodeURIComponent(form.dataset.subject)}&body=${encodeURIComponent(draft.value)}`;
    output.focus();
  });

  form.addEventListener('input', (event) => {
    if (!output.contains(event.target)) output.hidden = true;
  });

  output.querySelector('[data-copy]').addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(draft.value);
      status.textContent = form.dataset.copied;
    } catch {
      draft.focus();
      draft.select();
      status.textContent = form.dataset.copyFallback;
    }
  });
});

function initSectionReveals(signal) {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;

  const items = document.querySelectorAll([
    '.section-head', '.service-card', '.work-card:not(.featured.is-carousel > .work-card)',
    '.about-split > *',
    '.service-row', '.company-grid > div', '.timeline > div', '.archive h2:not(.section-head h2)',
    '.contact-box', '.contact-grid > div:not(.contact-box)', '.person', '.quote-layout fieldset',
    '.callout-inner'
  ].join(', '));
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(({ target, isIntersecting }) => {
      if (!isIntersecting) return;
      observer.unobserve(target);
      target.classList.add('section-enter');
    });
  }, { rootMargin: '0px 0px -24px 0px' });

  items.forEach((item) => {
    if (item.hidden || item.getBoundingClientRect().top >= window.innerHeight) observer.observe(item);
  });
  signal?.addEventListener('abort', () => observer.disconnect(), { once: true });
}

function initProjectCarousel(signal) {
  const stage = document.querySelector('.work-grid.featured');
  if (!stage || stage.children.length < 3) return;

  const horizontal = matchMedia('(max-width: 760px), (pointer: coarse), (prefers-reduced-motion: reduce)');
  let stopPinning;

  function updateCarousel() {
    stopPinning?.();
    stopPinning = horizontal.matches ? undefined : pinProjectCarousel(stage);
  }

  horizontal.addEventListener('change', updateCarousel, { signal });
  signal?.addEventListener('abort', () => stopPinning?.(), { once: true });
  updateCarousel();
}

function pinProjectCarousel(stage) {
  const hint = stage.previousElementSibling;
  hint.hidden = false;
  const controller = new AbortController();
  const { signal } = controller;

  const cards = [...stage.children];
  const links = cards.map((card) => card.querySelector('[data-gallery]'));
  const labels = { et: 'Tehtud tööd', en: 'Our work', ru: 'Наши работы' };
  const carousel = document.createElement('div');
  carousel.className = 'project-carousel';
  carousel.setAttribute('role', 'group');
  carousel.setAttribute('aria-label', labels[document.documentElement.lang] || labels.et);
  const pin = document.createElement('div');
  pin.className = 'project-carousel-pin';
  stage.before(carousel);
  carousel.append(pin);
  pin.append(stage);
  stage.classList.add('is-carousel');

  let active = -1;
  let frame = 0;
  const last = cards.length - 1;

  function show(index) {
    if (index === active) return;
    const focusedCard = cards.find((card) => card.contains(document.activeElement));
    active = index;
    cards[active].removeAttribute('aria-hidden');
    if (focusedCard && focusedCard !== cards[active]) links[active].focus({ preventScroll: true });

    const midpoint = Math.floor(cards.length / 2);
    cards.forEach((card, i) => {
      const offset = (i - active + cards.length + midpoint) % cards.length - midpoint;
      card.dataset.offset = offset;
      if (offset) card.setAttribute('aria-hidden', 'true');
      links[i].tabIndex = offset ? -1 : 0;
    });
  }

  function range() {
    return {
      start: carousel.getBoundingClientRect().top + window.scrollY - parseFloat(getComputedStyle(pin).top),
      travel: carousel.offsetHeight - pin.offsetHeight
    };
  }

  function fromScroll() {
    frame = 0;
    const { start, travel } = range();
    const progress = (window.scrollY - start) / Math.max(1, travel);
    show(Math.max(0, Math.min(last, Math.round(progress * last))));
  }

  function scheduleScroll() {
    if (!frame) frame = requestAnimationFrame(fromScroll);
  }

  function go(index) {
    const { start, travel } = range();
    const step = Math.max(0, Math.min(last, index));
    window.scrollTo({ top: start + travel * step / last, behavior: 'smooth' });
  }

  stage.addEventListener('click', (event) => {
    const index = cards.indexOf(event.target.closest('.work-card'));
    if (index < 0 || index === active) return;
    event.preventDefault();
    event.stopPropagation();
    go(index);
  }, { capture: true, signal });

  carousel.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    go(active + (event.key === 'ArrowRight' ? 1 : -1));
  }, { signal });

  window.addEventListener('scroll', scheduleScroll, { passive: true, signal });
  window.addEventListener('resize', scheduleScroll, { signal });
  fromScroll();

  return () => {
    controller.abort();
    cancelAnimationFrame(frame);
    hint.hidden = true;
    stage.classList.remove('is-carousel');
    cards.forEach((card, index) => {
      card.removeAttribute('aria-hidden');
      delete card.dataset.offset;
      links[index].removeAttribute('tabindex');
    });
    carousel.replaceWith(stage);
  };
}

initProjectCarousel();
initSectionReveals();

function initInteractiveHero() {
  const hero = document.querySelector('[data-hero]');
  if (!hero) return;

  const picker = hero.querySelector('.hero-picker');
  const switches = [...picker.querySelectorAll('[data-service]')];
  const scenes = hero.querySelectorAll('[data-scene]');
  const panels = hero.querySelectorAll('[data-hero-panel]');
  const visual = hero.querySelector('.hero-visual');
  const pointerMotion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');

  switches.forEach((button) => {
    button.addEventListener('click', () => {
      if (button.getAttribute('aria-pressed') === 'true') return;
      switches.forEach((option) => option.setAttribute('aria-pressed', String(option === button)));
      scenes.forEach((scene) => {
        const active = scene.dataset.scene === button.dataset.service;
        scene.classList.toggle('is-active', active);
        scene.setAttribute('aria-hidden', String(!active));
      });
      panels.forEach((panel) => {
        const active = panel.dataset.heroPanel === button.dataset.service;
        panel.classList.toggle('is-active', active);
        panel.setAttribute('aria-hidden', String(!active));
      });
    });
  });
  picker.hidden = false;

  let pointerFrame = 0;
  let pointer;
  hero.addEventListener('pointermove', (event) => {
    if (!pointerMotion.matches || event.pointerType !== 'mouse') return;
    pointer = event;
    if (pointerFrame) return;
    pointerFrame = requestAnimationFrame(() => {
      pointerFrame = 0;
      const rect = hero.getBoundingClientRect();
      visual.style.setProperty('--hero-pan-x', `${(pointer.clientX - rect.left - rect.width / 2) / rect.width * 20}px`);
      visual.style.setProperty('--hero-pan-y', `${(pointer.clientY - rect.top - rect.height / 2) / rect.height * 14}px`);
    });
  });
  function resetPointer() {
    cancelAnimationFrame(pointerFrame);
    pointerFrame = 0;
    visual.style.removeProperty('--hero-pan-x');
    visual.style.removeProperty('--hero-pan-y');
  }
  hero.addEventListener('pointerleave', resetPointer);
}

initInteractiveHero();
