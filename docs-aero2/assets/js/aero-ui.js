(function () {
  const base = document.querySelector('meta[name="base-url"]')?.content || '';
  const navLinks = [
    ['Inicio', './'],
    ['Modelo', 'pages/02-modelo/'],
    ['MDP', 'pages/03-mdp/'],
    ['DQN', 'pages/04-entrenamiento/'],
    ['Resultados', 'pages/05-resultados/'],
    ['Robustez', 'pages/07-robustez/'],
    ['Entrega', 'pages/11-entrega-rubrica/']
  ];

  function relativeUrl(path) {
    return base ? base.replace(/\/$/, '') + '/' + path : '../' + path;
  }

  const progress = document.createElement('div');
  progress.className = 'top-progress';
  document.body.appendChild(progress);

  const glow = document.createElement('div');
  glow.className = 'cursor-glow';
  document.body.appendChild(glow);

  const nav = document.createElement('nav');
  nav.className = 'aero-nav';
  nav.setAttribute('aria-label', 'Navegación principal');
  nav.innerHTML =
    '<a class="aero-nav__brand" href="' + relativeUrl('./') + '">' +
      '<span class="aero-nav__mark">A2</span>' +
      '<span class="aero-nav__brand-text">Aero 2 · Control DQN</span>' +
    '</a>' +
    '<div class="aero-nav__menu"></div>' +
    '<a class="aero-nav__github" href="https://github.com/diegomaarquez/Aero2_Inteligente" target="_blank" rel="noopener" aria-label="Abrir repositorio">↗</a>' +
    '<button class="aero-nav__toggle" type="button" aria-label="Abrir menú" aria-expanded="false"><span></span></button>';
  document.body.appendChild(nav);

  const menu = nav.querySelector('.aero-nav__menu');
  const path = window.location.pathname.replace(/\/+$/, '');
  navLinks.forEach(function (item) {
    const link = document.createElement('a');
    link.textContent = item[0];
    link.href = relativeUrl(item[1]);
    if ((item[1] === './' && /\/Aero2_Inteligente\/?$/.test(path)) ||
        (item[1] !== './' && path.includes(item[1].replace(/\/$/, '')))) {
      link.classList.add('active');
    }
    menu.appendChild(link);
  });

  const toggle = nav.querySelector('.aero-nav__toggle');
  toggle.addEventListener('click', function () {
    const open = menu.classList.toggle('open');
    toggle.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
  });
  menu.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () {
      menu.classList.remove('open');
      toggle.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
    });
  });

  window.addEventListener('scroll', function () {
    const h = document.documentElement;
    const max = h.scrollHeight - h.clientHeight;
    progress.style.width = (max > 0 ? h.scrollTop / max * 100 : 0) + '%';
    nav.classList.toggle('scrolled', h.scrollTop > 24);
  }, { passive: true });

  if (window.matchMedia('(pointer: fine)').matches) {
    window.addEventListener('pointermove', function (event) {
      glow.style.left = event.clientX + 'px';
      glow.style.top = event.clientY + 'px';
    }, { passive: true });
  }

  const revealTargets = document.querySelectorAll(
    '.aero-hero, .aero-intro, .aero-status, .aero-chapters, .main h1, .main h2, .main table, .main pre'
  );
  revealTargets.forEach(function (element) { element.classList.add('reveal'); });

  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: .08, rootMargin: '0px 0px -40px' });
    revealTargets.forEach(function (element) { observer.observe(element); });
  } else {
    revealTargets.forEach(function (element) { element.classList.add('visible'); });
  }

  const figure = document.querySelector('.aero-hero__figure');
  const image = figure && figure.querySelector('img');
  if (figure && image && window.matchMedia('(pointer: fine)').matches) {
    figure.addEventListener('pointermove', function (event) {
      const rect = figure.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - .5;
      const y = (event.clientY - rect.top) / rect.height - .5;
      image.style.transform = 'rotateY(' + (x * 5) + 'deg) rotateX(' + (y * -5) + 'deg) scale(1.015)';
    });
    figure.addEventListener('pointerleave', function () {
      image.style.transform = '';
    });
  }

  document.querySelectorAll('.aero-chapter').forEach(function (card) {
    card.addEventListener('pointermove', function (event) {
      if (!window.matchMedia('(pointer: fine)').matches) return;
      const rect = card.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - .5;
      const y = (event.clientY - rect.top) / rect.height - .5;
      card.style.transform = 'translateY(-7px) rotateY(' + (x * 4) + 'deg) rotateX(' + (y * -4) + 'deg)';
    });
    card.addEventListener('pointerleave', function () {
      card.style.transform = '';
    });
  });
})();
