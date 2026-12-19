(function () {
  // Druk Text Wide Cyr: если шрифт есть (локально или в assets/fonts), включаем фирменный трекинг −6 %
  if (document.fonts && document.fonts.load) {
    document.fonts.load('500 20px "Druk Text Wide Cyr"').then(function (list) {
      if (list.length && document.fonts.check('500 20px "Druk Text Wide Cyr"')) {
        document.documentElement.classList.add('has-druk');
      }
    });
  }

  // Фоновое видео первого экрана
  var video = document.querySelector('.hero__video');
  if (video) {
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
    if (reduce.matches) {
      video.removeAttribute('autoplay');
      video.pause();
    } else {
      video.muted = true;
      var tryPlay = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
      tryPlay();
      // экономим батарею: пауза, когда первый экран не виден
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (entries) {
          entries.forEach(function (e) { e.isIntersecting ? tryPlay() : video.pause(); });
        }, { threshold: 0.05 }).observe(video);
      }
      document.addEventListener('visibilitychange', function () { if (!document.hidden) tryPlay(); });
    }
  }

  // Бегущая мозаика фото: клонируем набор, пока лента не перекроет экран, и сдвигаем ровно на один набор
  function setupMarquee() {
    document.querySelectorAll('.gallery__track').forEach(function (track) {
      if (!track._set) track._set = Array.prototype.slice.call(track.children);
      track.querySelectorAll('[data-clone]').forEach(function (n) { n.remove(); });
      var first = track._set[0], last = track._set[track._set.length - 1];
      var setW = last.offsetLeft + last.offsetWidth - first.offsetLeft + 8;
      var copies = Math.ceil(window.innerWidth / setW) + 1;
      for (var c = 0; c < copies; c++) track._set.forEach(function (n) {
        var k = n.cloneNode(true); k.setAttribute('data-clone', ''); k.setAttribute('aria-hidden', 'true'); k.loading = 'eager'; track.appendChild(k);
      });
      track.style.setProperty('--shift', setW + 'px');
      track.style.setProperty('--dur', Math.round(setW / 32) + 's');
    });
  }
  setupMarquee();
  var rt; window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(setupMarquee, 200); });

  // Мобильное меню
  var header = document.querySelector('.header');
  var burger = document.querySelector('.header__burger');
  if (burger) {
    burger.addEventListener('click', function () {
      var open = header.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open);
    });
    header.querySelectorAll('.header__nav a').forEach(function (a) {
      a.addEventListener('click', function () { header.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false'); });
    });
  }

  // Табы направлений
  var img = document.getElementById('showcaseImg');
  var title = document.getElementById('showcaseTitle');
  document.querySelectorAll('.showcase__tabs button').forEach(function (btn, i, all) {
    btn.addEventListener('click', function () {
      all.forEach(function (b) { b.classList.remove('is-active'); b.setAttribute('aria-selected', 'false'); });
      btn.classList.add('is-active');
      btn.setAttribute('aria-selected', 'true');
      img.style.opacity = '0';
      var next = new Image();
      next.onload = function () { img.src = btn.dataset.img; img.style.opacity = '1'; };
      next.src = btn.dataset.img;
      title.innerHTML = btn.dataset.title;
    });
  });

  // Форма заявки (без бэкенда: проверка полей и сообщение)
  var form = document.getElementById('requestForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      ['name', 'phone'].forEach(function (n) {
        var f = form.elements[n];
        var bad = !f.value.trim();
        f.closest('.field').classList.toggle('is-error', bad);
        if (bad) ok = false;
      });
      var status = form.querySelector('.form__status');
      if (!ok) { status.style.color = '#d0342c'; status.textContent = 'Заполните имя и телефон'; return; }
      status.style.color = '';
      status.textContent = 'Спасибо! Перезвоним в рабочее время.';
      form.reset();
    });
  }
})();
