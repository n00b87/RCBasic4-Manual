/* ============================================================
   theme.js - Tema claro/oscuro (RCBasic 4.13)
   Va en el <head> (sin defer) para aplicar el tema ANTES de pintar y evitar parpadeo.
   Orden de prioridad: elección guardada > preferencia del sistema > oscuro.
   ============================================================ */
(function () {
  var root = document.documentElement;
  var KEY = "rcbasic-theme";
  root.classList.add("js");

  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  var mq = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function systemTheme() { return mq && mq.matches ? "light" : "dark"; }
  root.setAttribute("data-theme", saved === "light" || saved === "dark" ? saved : systemTheme());

  // Actualiza título/aria del botón según el tema activo
  function syncButton() {
    var btn = document.getElementById("themeToggle");
    if (!btn) return;
    var light = root.getAttribute("data-theme") === "light";
    btn.setAttribute("aria-pressed", light ? "true" : "false");
    btn.title = light ? "Switch to dark theme" : "Switch to light theme";
  }

  // Cambia de tema al instante y desvanece encima un velo del color anterior.
  // Solo se anima la opacidad de un elemento, así que no da tirones.
  function applyTheme(next) {
    var old = getComputedStyle(document.body).backgroundColor;
    root.setAttribute("data-theme", next);
    syncButton();
    var veil = document.createElement("div");
    if (!veil.animate) return;
    veil.style.cssText = "position:fixed;inset:0;z-index:9999;pointer-events:none;background:" + old;
    document.body.appendChild(veil);
    veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 350, easing: "ease-out" })
      .onfinish = function () { veil.remove(); };
  }

  document.addEventListener("DOMContentLoaded", function () {
    var btn = document.getElementById("themeToggle");
    syncButton();
    if (!btn) return;
    btn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      try { localStorage.setItem(KEY, next); } catch (e) {}
      applyTheme(next);
    });
  });

  // Si el usuario nunca eligió, sigue los cambios del sistema
  if (mq && mq.addEventListener) {
    mq.addEventListener("change", function () {
      var s = null;
      try { s = localStorage.getItem(KEY); } catch (e) {}
      if (!s) { root.setAttribute("data-theme", systemTheme()); syncButton(); }
    });
  }

  // Seguridad: si animations.js no carga, no dejamos contenido oculto
  setTimeout(function () { if (!window.__rcAnim) root.classList.add("no-anim"); }, 3500);
})();