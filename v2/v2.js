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

  // Слайдер «Своя техника и производство»
  var base = document.querySelector('.base');
  if (base) {
    var imgs = base.querySelectorAll('.base__imgs img'), tabs = base.querySelectorAll('.base__tabs button');
    var cur = base.querySelector('[data-cur]'), i = 0;
    var go = function (n) {
      i = (n + imgs.length) % imgs.length;
      imgs.forEach(function (im, k) { im.classList.toggle('is-on', k === i); });
      tabs.forEach(function (t, k) { t.classList.toggle('is-on', k === i); });
      cur.textContent = ('0' + (i + 1)).slice(-2);
    };
    base.querySelector('[data-prev]').addEventListener('click', function () { go(i - 1); });
    base.querySelector('[data-next]').addEventListener('click', function () { go(i + 1); });
    tabs.forEach(function (t, k) { t.addEventListener('click', function () { go(k); }); });
  }

  // Табы пресс-центра (визуальное переключение)
  document.querySelectorAll('.news__tabs button').forEach(function (b, k, all) {
    b.addEventListener('click', function () { all.forEach(function (x) { x.classList.toggle('is-on', x === b); }); });
  });
})();
