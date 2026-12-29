// Toma el enlace de descarga y la versión de version.json.
// El href escrito en el HTML queda como respaldo si el JSON no carga.
(function () {
  // Rutas donde buscar version.json (relativas a la página HTML)
  var rutas = ['../version.json', 'version.json', '../file_js/version.json'];

  function cargar(i) {
    if (i >= rutas.length) { console.warn('No se pudo cargar version.json'); return; }
    fetch(rutas[i], { cache: 'no-cache' })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(aplicar)
      .catch(function () { cargar(i + 1); });
  }

  function aplicar(d) {
    document.querySelectorAll('a[data-download]').forEach(function (a) {
      if (d.url) a.href = d.url;
    });
    document.querySelectorAll('[data-version-label]').forEach(function (el) {
      if (d.version) el.textContent = el.getAttribute('data-version-label').replace('{v}', d.version);
    });
  }

  cargar(0);
})();