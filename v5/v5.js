(function () {
  // Фоновое видео первого экрана
  var video = document.querySelector('.hero__video');
  if (video) {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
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

  // Меню на планшете и телефоне
  var top = document.querySelector('.top'), burger = document.querySelector('.burger');
  if (burger) {
    burger.addEventListener('click', function () {
      var open = top.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    top.querySelectorAll('.top__nav a').forEach(function (a) {
      a.addEventListener('click', function () { top.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false'); });
    });
  }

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
      if (!ok) { note.textContent = 'Заполните имя и телефон'; note.classList.remove('is-ok'); return; }
      note.textContent = 'Спасибо! Перезвоним в течение рабочего дня.'; note.classList.add('is-ok'); form.reset();
    });
  }
})();
