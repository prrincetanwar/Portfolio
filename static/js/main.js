(() => {
  const root = document.documentElement;
  const theme = document.querySelector('[data-theme-toggle]');
  const dark = () => (root.dataset.theme || 'dark') === 'dark';
  function setTheme() {
    theme.setAttribute('aria-pressed', String(dark()));
    document.querySelector('meta[name="theme-color"]').content = dark() ? '#07111f' : '#f7f9ff';
  }
  setTheme();
  theme.hidden = false;
  theme.addEventListener('click', () => {
    root.dataset.theme = dark() ? 'light' : 'dark';
    setTheme();
    try { localStorage.setItem('portfolio-theme', root.dataset.theme); } catch {}
  });

  const menu = document.querySelector('#menu');
  const nav = document.querySelector('#mainNav');
  const header = document.querySelector('.mast');
  const links = [...nav.querySelectorAll('a')];
  const page = document.body.dataset.page;
  const sections = page === 'home' ? links.map(link => document.getElementById(link.hash.slice(1))) : [];
  function closeMenu() {
    menu.setAttribute('aria-expanded', 'false');
    nav.classList.remove('open');
  }
  menu.hidden = false;
  header.classList.add('ready');
  menu.addEventListener('click', () => {
    if (nav.classList.contains('open')) return closeMenu();
    nav.classList.add('open');
    menu.setAttribute('aria-expanded', 'true');
    links[0].focus();
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
      closeMenu();
      menu.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!menu.contains(event.target)) closeMenu();
  });
  header.addEventListener('focusout', event => {
    if (event.relatedTarget && !header.contains(event.relatedTarget)) closeMenu();
  });
  matchMedia('(min-width: 1200px)').addEventListener('change', closeMenu);
  const progress = document.querySelector('#scrollProgress');
  const back = document.querySelector('#backToTop');
  let active;
  function update() {
    const total = root.scrollHeight - innerHeight;
    const threshold = header.offsetHeight + 55;
    let current = sections.length ? 'home' : page;
    for (const section of sections) {
      if (section.getBoundingClientRect().top > threshold) break;
      current = section.id;
    }
    if (sections.length && scrollY > 0 && scrollY >= total - 1) current = sections.at(-1).id;
    progress.style.transform = 'scaleX(' + (total > 0 ? scrollY / total : 0) + ')';
    back.hidden = scrollY < 450;
    if (current === active) return;
    active = current;
    links.forEach(link => {
      if (link.hash === '#' + current) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  back.addEventListener('click', () => {
    if (location.hash) history.replaceState(null, '', location.pathname + location.search);
    window.scrollTo(0, 0);
    document.querySelector('.brand').focus({preventScroll: true});
  });
  let pending = false;
  function scheduleUpdate() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => {
      pending = false;
      update();
    });
  }
  window.addEventListener('scroll', scheduleUpdate, {passive: true});
  window.addEventListener('resize', scheduleUpdate);
  window.addEventListener('load', scheduleUpdate);
  scheduleUpdate();

  const filters = document.querySelector('.filters');
  if (filters) {
    const cards = [...document.querySelectorAll('[data-categories]')];
    function filterBy(category) {
      filters.querySelectorAll('button').forEach(button =>
        button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
      cards.forEach(card => {
        card.hidden = category !== 'all' && !card.dataset.categories.split(' ').includes(category);
      });
      document.querySelectorAll('.collection').forEach(group => {
        group.hidden = !group.querySelector('[data-categories]:not([hidden])');
      });
      const count = cards.filter(card => !card.hidden).length;
      document.querySelector('#result-count').textContent = count === 1 ? '1 project' : count + ' projects';
      scheduleUpdate();
    }
    filters.hidden = false;
    filters.addEventListener('click', event => {
      if (event.target.dataset.filter) filterBy(event.target.dataset.filter);
    });
    function followHash() {
      const id = location.hash.slice(1);
      if (page === 'home' && ['evexa', 'codehub'].includes(id)) {
        location.replace('/projects/#' + id);
        return;
      }
      const match = cards.find(card => card.id === id);
      if (!match) return;
      if (match.hidden) filterBy('all');
      // Fragment restoration can race a resize, web fonts or the browser's reload position.
      document.fonts.ready.then(() => requestAnimationFrame(() => {
        if (location.hash === '#' + match.id) match.scrollIntoView({behavior: 'instant'});
      }));
    }
    window.addEventListener('hashchange', followHash);
    window.addEventListener('pageshow', followHash);
    followHash();
  }

  document.querySelectorAll('.notice button').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => button.parentElement.remove());
  });
  const form = document.querySelector('#contactForm');
  if (form) {
    const send = form.querySelector('button');
    function sending(busy) {
      send.disabled = busy;
      send.querySelector('span').textContent = busy ? 'Sending…' : 'Send message';
    }
    form.addEventListener('submit', () => sending(true));
    window.addEventListener('pageshow', () => sending(false));
    form.querySelector('[aria-invalid=true]')?.focus();
  }
})();
