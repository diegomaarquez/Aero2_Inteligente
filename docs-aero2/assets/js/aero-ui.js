(function () {
  const base = document.querySelector('meta[name="base-url"]')?.content || '';
  const root = (base.replace(/\/+$/, '') || '') + '/';
  const navLinks = [
    ['Inicio', '', ''],
    ['Diseño del sistema', '01', 'pages/01-diseno/'],
    ['Modelo y entorno', '02', 'pages/02-modelo/'],
    ['Formulación MDP', '03', 'pages/03-mdp/'],
    ['Entrenamiento DQN', '04', 'pages/04-entrenamiento/'],
    ['Resultados', '05', 'pages/05-resultados/'],
    ['Pruebas experimentales', '06', 'pages/06-experimental/'],
    ['Robustez', '07', 'pages/07-robustez/'],
    ['Plan de trabajo', '08', 'pages/08-plan/'],
    ['Ejecución', '09', 'pages/09-ejecucion/'],
    ['Conclusiones', '10', 'pages/10-conclusiones/'],
    ['Entrega y rúbrica', '11', 'pages/11-entrega-rubrica/']
  ];

  const progress = document.createElement('div');
  progress.className = 'aero-progress';
  progress.setAttribute('aria-hidden', 'true');
  document.body.appendChild(progress);

  const rail = document.createElement('aside');
  rail.className = 'aero-rail';
  rail.innerHTML =
    '<a class="aero-rail__brand" href="' + root + '">' +
      '<span class="aero-rail__mark">A2</span>' +
      '<span class="aero-rail__brand-copy">Aero 2<small>Control inteligente</small></span>' +
    '</a>' +
    '<p class="aero-rail__label">Cuaderno del proyecto</p>' +
    '<nav id="aero-project-menu" class="aero-rail__menu" aria-label="Contenido del proyecto"></nav>' +
    '<div class="aero-rail__bottom">' +
      '<p>Proyecto final · Control Inteligente<br>Equipos 1 y 2 · Configuración 1 GDL</p>' +
      '<a class="aero-rail__source" href="https://github.com/diegomaarquez/Aero2_Inteligente" target="_blank" rel="noopener noreferrer">Código fuente <span aria-hidden="true">↗</span></a>' +
    '</div>' +
    '<button class="aero-menu-toggle" type="button" aria-label="Abrir navegación" aria-expanded="false">' +
      '<span></span><span></span>' +
    '</button>';
  document.body.appendChild(rail);

  const menu = rail.querySelector('.aero-rail__menu');
  const currentPath = window.location.pathname.replace(/\/+$/, '') || '/';
  navLinks.forEach(function (item, index) {
    const link = document.createElement('a');
    const href = root + item[2];
    link.href = href;
    if (item[1]) {
      const number = document.createElement('span');
      number.textContent = item[1];
      link.appendChild(number);
    }
    link.appendChild(document.createTextNode(item[0]));
    const targetPath = new URL(href, window.location.origin).pathname.replace(/\/+$/, '') || '/';
    if (targetPath === currentPath) {
      link.classList.add('active');
      link.setAttribute('aria-current', 'page');
    }
    if (index === 0) link.setAttribute('aria-label', 'Inicio');
    menu.appendChild(link);
  });

  const toggle = rail.querySelector('.aero-menu-toggle');
  const mobileLayout = window.matchMedia('(max-width: 760px)');
  toggle.setAttribute('aria-controls', 'aero-project-menu');

  function closeMenu() {
    rail.classList.remove('menu-open');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Abrir navegación');
    menu.inert = mobileLayout.matches;
  }

  function syncMenuLayout() {
    if (mobileLayout.matches) {
      menu.inert = !rail.classList.contains('menu-open');
    } else {
      closeMenu();
    }
  }

  toggle.addEventListener('click', function () {
    const open = rail.classList.toggle('menu-open');
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Cerrar navegación' : 'Abrir navegación');
    menu.inert = mobileLayout.matches && !open;
  });

  menu.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', closeMenu);
  });

  document.addEventListener('click', function (event) {
    if (mobileLayout.matches && !rail.contains(event.target)) closeMenu();
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && rail.classList.contains('menu-open')) {
      closeMenu();
      toggle.focus();
    }
  });

  function updateProgress() {
    const page = document.documentElement;
    const scrollable = page.scrollHeight - page.clientHeight;
    const amount = scrollable > 0 ? page.scrollTop / scrollable : 0;
    progress.style.transform = 'scaleX(' + amount + ')';
  }

  window.addEventListener('scroll', updateProgress, { passive: true });
  window.addEventListener('resize', syncMenuLayout);
  syncMenuLayout();
  updateProgress();

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const revealTargets = document.querySelectorAll(
    '.aero-hero__copy, .aero-hero__visual, .aero-project-line, .aero-section, .aero-focus, .aero-chapter, .aero-evidence, .main h1, .main h2, .main table, .main pre'
  );

  if (!reducedMotion && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: .08, rootMargin: '0px 0px -24px' });

    revealTargets.forEach(function (element) {
      element.classList.add('reveal');
      observer.observe(element);
    });
  } else {
    revealTargets.forEach(function (element) {
      element.classList.add('visible');
    });
  }
})();
