(function () {
  // Стрелки в кнопках: две копии, чтобы при наведении стрелка «проезжала» насквозь
  document.querySelectorAll('.btn__c > svg, .arr > svg, .proj__go > svg').forEach(function (svg) {
    var box = document.createElement('span');
    var href = (svg.querySelector('use') || {}).getAttribute ? svg.querySelector('use').getAttribute('href') : '';
    box.className = 'ax' + (href === '#i-al' ? ' ax--l' : href === '#i-atr' ? ' ax--d' : '');
    box.setAttribute('aria-hidden', 'true');
    svg.parentNode.insertBefore(box, svg);
    box.appendChild(svg);
    box.appendChild(svg.cloneNode(true));
  });
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Фоновое видео первого экрана
  var video = document.querySelector('.hero__video');
  if (video) {
    if (reduce) {
      video.removeAttribute('autoplay'); video.pause();
    } else {
      video.muted = true;
      var play = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
      play();
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) { es.forEach(function (e) { e.isIntersecting ? play() : video.pause(); }); }, { threshold: 0.05 }).observe(video);
      }
      document.addEventListener('visibilitychange', function () { if (!document.hidden) play(); });
    }
  }

  // Тень шапки при прокрутке
  var hdr = document.querySelector('.hdr');
  var onScroll = function () { hdr.classList.toggle('is-scrolled', window.scrollY > 10); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // Мобильное меню
  var menu = document.getElementById('menu');
  var openBtn = document.querySelector('.hdr .ic--menu');
  var closeBtn = menu.querySelector('.menu__close');
  function setMenu(open) {
    menu.classList.toggle('is-open', open);
    menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    openBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.body.classList.toggle('menu-open', open);
    if (open) closeBtn.focus(); else openBtn.focus({ preventScroll: true });
  }
  openBtn.addEventListener('click', function () { setMenu(true); });
  closeBtn.addEventListener('click', function () { setMenu(false); });
  menu.addEventListener('click', function (e) {
    if (e.target === menu || e.target.closest('.menu__nav a, .menu__cta')) setMenu(false);
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('is-open')) setMenu(false); });

  // Появление блоков при прокрутке
  var counters = [].slice.call(document.querySelectorAll('[data-count]'));
  function countUp(el) {
    var to = +el.dataset.count, from = +(el.dataset.from || 0), t0 = null, dur = 1400;
    if (reduce) return;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(from + (to - from) * e);
      if (p < 1) requestAnimationFrame(step);
    }
    el.textContent = from; requestAnimationFrame(step);
  }
  var targets = [].slice.call(document.querySelectorAll('.rv, .stages'));
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        el.classList.add('is-in');
        el.querySelectorAll('[data-count]').forEach(countUp);
        io.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
    targets.forEach(function (el) { io.observe(el); });
    // соты на карте — по очереди
    document.querySelectorAll('.geo__pts polygon').forEach(function (p, i) { p.style.transitionDelay = (0.5 + i * 0.05) + 's'; });
    document.querySelectorAll('.geo__city').forEach(function (p, i) { p.style.transitionDelay = (0.9 + i * 0.09) + 's'; });
  } else {
    targets.forEach(function (el) { el.classList.add('is-in'); });
  }

  // Портфолио: стрелки меняют главный объект
  var projs = document.querySelector('.projs');
  document.querySelectorAll('.arr').forEach(function (b) {
    b.addEventListener('click', function () {
      var items = projs.children;
      if (+b.dataset.dir > 0) projs.appendChild(items[0]); else projs.insertBefore(items[items.length - 1], items[0]);
      projs.classList.remove('is-swap'); void projs.offsetWidth; projs.classList.add('is-swap');
    });
  });

  // Выпадающий список: цвет текста после выбора
  var sel = document.querySelector('.form__sel select');
  if (sel) sel.addEventListener('change', function () { sel.classList.toggle('has-val', !!sel.value); });

  // Форма заявки: проверка обязательных полей
  var form = document.querySelector('.form');
  if (form) {
    var note = form.querySelector('.form__note');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      ['name', 'phone'].forEach(function (n) {
        var f = form.elements[n], bad = !f.value.trim() || (n === 'phone' && f.value.replace(/\D/g, '').length < 9);
        f.classList.toggle('is-err', bad); if (bad) ok = false;
      });
      var agree = form.querySelector('.form__agree input');
      if (!agree.checked) ok = false;
      if (!ok) { note.textContent = 'Заполните имя, телефон и отметьте согласие'; note.className = 'form__note is-bad'; return; }
      note.textContent = 'Спасибо! Перезвоним в течение рабочего дня.'; note.className = 'form__note is-ok'; form.reset();
      if (sel) sel.classList.remove('has-val');
    });
  }
})();
