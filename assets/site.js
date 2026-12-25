/* The Menu button that folds this site's own links on a phone, and the year in
   the footer. The theme and the reading font belong to the ImpactMojo bar above
   the header (assets/site-chrome). It keeps the choices under ind.theme and
   reading-font, and a small inline script in each page's <head> applies them
   before first paint, so nothing flashes. */
(function () {
  'use strict';
  var menuBtn = document.getElementById('menuBtn');
  var nav = document.getElementById('siteNav');

  function closeMenu(focusBack) {
    if (!nav || !nav.classList.contains('open')) return;
    nav.classList.remove('open'); menuBtn.setAttribute('aria-expanded', 'false');
    if (focusBack) menuBtn.focus();
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = !nav.classList.contains('open');
      nav.classList.toggle('open', open); menuBtn.setAttribute('aria-expanded', String(open));
    });
  }
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenu(true); });
  document.addEventListener('click', function (e) { if (!e.target.closest('.top')) closeMenu(false); });

  var y = document.getElementById('copyrightYear');
  if (y) y.textContent = new Date().getFullYear();
})();
