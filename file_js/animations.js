/* ============================================================
   animations.js - Animaciones de RCBasic 4.13 (se carga con defer)
   - Barra de progreso de lectura + cabecera compacta al hacer scroll
   - Aparición escalonada de secciones (IntersectionObserver)
   - Inclinación 3D de las tarjetas de ejemplos
   - Brillo del póster que sigue al cursor
   Con prefers-reduced-motion solo queda la barra de progreso.
   ============================================================ */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  window.__rcAnim = true;

  // ---------- Barra de progreso + cabecera ----------
  var header = document.querySelector(".header");
  var bar = document.createElement("div");
  bar.className = "scroll-progress";
  bar.setAttribute("aria-hidden", "true");
  document.body.appendChild(bar);

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      var y = window.scrollY || document.documentElement.scrollTop;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, y / max) : 0) + ")";
      if (header) header.classList.toggle("scrolled", y > 24);
      ticking = false;
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", onScroll);
  onScroll();

  if (reduce) {
    document.documentElement.classList.add("no-anim");
    return;
  }

  // ---------- Aparición al hacer scroll ----------
  // Los elementos a animar están listados en theme-anim.css (html.js ... :is(...)).
  var REVEAL = ".container-body > h1, .container-body > h2, .container-body > h3, .container-body > p, " +
    ".container-body > ul, .container-body > pre, .container-body > details, .container-body > .tool, " +
    ".container-body > .icons-skill, .container-body > .video-center, .poster, .poster-feats li, " +
    ".new-version-div, .yt-thumb, .download-panel, .preview, .card-ex, .footer-container > *";
  var STAGGER = ".poster-feats li, .yt-thumb, .card-ex, .footer-container > *";

  var items = Array.prototype.slice.call(document.querySelectorAll(REVEAL));
  var seen = new Map();
  items.forEach(function (el) {
    if (!el.matches(STAGGER)) return;
    var n = seen.get(el.parentNode) || 0;
    seen.set(el.parentNode, n + 1);
    var step = el.classList.contains("card-ex") ? n % 4 : Math.min(n, 5);  // tarjetas: por columna
    el.style.setProperty("--d", step * 80 + "ms");
  });

  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-visible"); io.unobserve(e.target); }
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("is-visible"); });
  }

  // ---------- Inclinación 3D de las tarjetas (solo con ratón) ----------
  if (window.matchMedia("(hover: hover)").matches) {
    document.querySelectorAll(".card-ex > div").forEach(function (card) {
      card.addEventListener("pointermove", function (e) {
        var r = card.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - 0.5;
        var y = (e.clientY - r.top) / r.height - 0.5;
        card.style.setProperty("--ry", (x * 10).toFixed(2) + "deg");
        card.style.setProperty("--rx", (-y * 10).toFixed(2) + "deg");
      });
      card.addEventListener("pointerleave", function () {
        card.style.setProperty("--rx", "0deg");
        card.style.setProperty("--ry", "0deg");
      });
    });

    // ---------- Brillo del póster que sigue al cursor ----------
    var poster = document.querySelector(".poster");
    if (poster) {
      poster.addEventListener("pointermove", function (e) {
        var r = poster.getBoundingClientRect();
        poster.style.setProperty("--mx", e.clientX - r.left + "px");
        poster.style.setProperty("--my", e.clientY - r.top + "px");
      });
    }
  }
})();