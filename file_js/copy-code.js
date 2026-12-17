/* ============================================================
   copy-code.js - Botón "copiar" de los bloques de código
   Uso: <button class="copy-btn" onclick="copyCode(this)">
   ============================================================ */

const ICON_COPY  = '<img src="../assets/icon/copy-icon.png" width="16" height="16" alt="Copiar">';
const ICON_CHECK = '<img src="../assets/icon/check.png" width="16" height="16" alt="Copiado">';

// Muestra un icono temporal y luego restaura el de copiar
function flashButton(btn, html) {
  btn.innerHTML = html;
  setTimeout(() => { btn.innerHTML = ICON_COPY; }, 2000);
}

// Plan B para navegadores/contextos sin navigator.clipboard (p. ej. abrir con file://)
function fallbackCopy(text) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(ta);
  return ok;
}

function copyCode(btn) {
  const codeEl = btn.parentElement.querySelector("code");
  if (!codeEl) return;                       // evita error si no hay <code>
  const code = codeEl.innerText;

  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(code)
      .then(() => flashButton(btn, ICON_CHECK))
      .catch(() => flashButton(btn, fallbackCopy(code) ? ICON_CHECK : "Error"));
  } else {
    flashButton(btn, fallbackCopy(code) ? ICON_CHECK : "Error");
  }
}
