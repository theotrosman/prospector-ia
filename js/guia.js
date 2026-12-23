/* ===== LA GUÍA =====
   El bot, abajo a la izquierda en todas las pestañas: da un consejo según lo que estás viendo y te muestra dónde tocar.
   Habla solo una vez por día en cada pestaña; después espera a que lo toques. No guarda ni manda ningún dato.
   Los consejos de adentro de Prospección no están acá: los manda la herramienta, que se descarga recién con el PIN. */
(function () {
  'use strict';
  const NOMBRE = 'la guía';
  const CONSEJOS = {
    pin: () => [{ t: 'Ingresá el PIN para entrar. Tenés 3 intentos cada 4 horas.' }],
  };

  const CARA = `<svg viewBox="66 8 128 104" aria-hidden="true" focusable="false"><path d="M130 38 V24" stroke="#2b2f36" stroke-width="5" stroke-linecap="round"/><circle class="g-led" cx="130" cy="19" r="7" fill="#F47B20"/>
    <rect x="72" y="58" width="12" height="26" rx="6" fill="#2b2f36"/><rect x="176" y="58" width="12" height="26" rx="6" fill="#2b2f36"/><rect x="80" y="36" width="100" height="68" rx="22" fill="#F47B20"/><rect x="90" y="47" width="80" height="46" rx="14" fill="#16181c"/>
    <g class="g-ojos" fill="#fff"><rect x="107" y="58" width="11" height="17" rx="5.5"/><rect x="142" y="58" width="11" height="17" rx="5.5"/></g><path d="M122 82 q8 6 16 0" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round"/></svg>`;
  const CSS = `body.con-guia{padding-bottom:88px}#guia{position:fixed;left:16px;bottom:16px;z-index:40;display:flex;align-items:flex-end;gap:10px;font-family:Inter,system-ui,sans-serif;pointer-events:none}#guia[hidden]{display:none}#guia>*{pointer-events:auto}
#guia-b{position:relative;width:64px;height:64px;flex:none;padding:7px;border:2px solid #16181c;border-radius:20px;background:#fff;cursor:pointer;transition:transform .15s ease-out}#guia-b:hover{transform:translateY(-3px)}#guia-b svg{display:block;width:100%;height:100%}
#guia-b.nuevo::after{content:"";position:absolute;right:-5px;top:-5px;width:14px;height:14px;border-radius:50%;background:#c0392b;border:2px solid #fff}
#guia-g{position:relative;width:310px;max-width:calc(100vw - 118px);padding:14px 16px 12px;border-radius:16px 16px 16px 4px;background:#16181c;color:#fff;box-shadow:0 10px 28px rgba(0,0,0,.22);transform-origin:0 100%;animation:guia-sale .2s ease-out}#guia-g[hidden]{display:none}
#guia-g p{margin:0 22px 12px 0;font-size:.92rem;line-height:1.5}#guia-g div{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
#guia-g button{min-height:36px;padding:0 13px;border-radius:9px;border:1px solid #6a6e76;background:none;color:#fff;font:inherit;font-size:.84rem;font-weight:700;cursor:pointer}#guia-g button:hover{background:#2f3238}#guia-g button.si{background:#F47B20;border-color:#F47B20;color:#1a0d02}#guia-g button.si:hover{background:#ff9340}
#guia-g #guia-x{position:absolute;right:4px;top:4px;width:36px;min-height:36px;padding:0;border:0;font-size:1.1rem}#guia-g #guia-m{margin-left:auto;padding:0 2px;border:0;font-weight:500;font-size:.78rem;color:#c9ccd2;text-decoration:underline;text-underline-offset:3px}#guia-g #guia-m:hover{background:none;color:#fff}
#guia button:focus-visible{outline:3px solid #f7b27c;outline-offset:2px}
.guia-foco{outline:4px solid #F47B20!important;outline-offset:5px!important;border-radius:8px;animation:guia-late .7s ease-in-out 3}
@keyframes guia-late{50%{outline-color:#ffd2ad}}@keyframes guia-sale{from{opacity:0;transform:scale(.94)}}@keyframes guia-pest{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}
#guia .g-ojos{transform-origin:130px 67px;animation:guia-pest 5s infinite}
@media(max-width:560px){#guia{left:10px;bottom:10px;gap:8px}#guia-b{width:54px;height:54px;border-radius:17px}#guia-g button{min-height:42px}}
@media(prefers-reduced-motion:reduce){#guia *,.guia-foco{animation:none!important;transition:none!important}}`;

  let mem = {};
  try { mem = JSON.parse(localStorage.getItem('guia') || '{}') || {}; } catch (_) { /* sin memoria: habla igual */ }
  const recordar = () => { try { localStorage.setItem('guia', JSON.stringify(mem)); } catch (_) { /* modo privado */ } };
  const hoy = () => new Date().toDateString();
  let el, vista = '', lista = [], i = 0, reloj = null, adentro = null;

  function armar() {
    if (el) return;
    document.head.appendChild(Object.assign(document.createElement('style'), { textContent: CSS }));
    el = Object.assign(document.createElement('div'), { id: 'guia', hidden: true });
    el.innerHTML = `<button id="guia-b" aria-label="Consejos de ${NOMBRE}" aria-expanded="false">${CARA}</button>
      <section id="guia-g" role="status" hidden><button id="guia-x" aria-label="Cerrar">✕</button><p></p><div><button class="si" id="guia-v">Mostrame</button><button id="guia-o">Otro consejo</button><button id="guia-m"></button></div></section>`;
    document.body.appendChild(el);
    document.body.classList.add('con-guia');  // para que nunca tape el último botón
    const g = q('guia-g');
    q('guia-b').addEventListener('click', () => g.hidden ? hablar() : callar());
    q('guia-x').addEventListener('click', callar);
    q('guia-o').addEventListener('click', () => { i = (i + 1) % lista.length; hablar(); });
    q('guia-v').addEventListener('click', mostrar);
    q('guia-m').addEventListener('click', () => { mem.callado = !mem.callado; recordar(); boton(); if (mem.callado) callar(); });
    g.addEventListener('pointerenter', () => clearTimeout(reloj)); g.addEventListener('focusin', () => clearTimeout(reloj));
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && !g.hidden) callar(); });
  }
  const q = id => document.getElementById(id);
  const boton = () => { q('guia-m').textContent = mem.callado ? 'Volver a hablar solo' : 'No hablar solo'; };
  const donde = c => { try { return c && c.ver ? [...document.querySelectorAll(c.ver)].find(x => x.offsetParent) : null; } catch (_) { return null; } };

  function hablar() {
    if (!lista.length) return;
    clearTimeout(reloj);
    const c = lista[i] || lista[0];
    q('guia-g').querySelector('p').textContent = c.t;
    q('guia-v').hidden = !donde(c); q('guia-v').textContent = c.boton || 'Mostrame'; q('guia-o').hidden = lista.length < 2;
    boton(); q('guia-g').hidden = false; q('guia-b').classList.remove('nuevo'); q('guia-b').setAttribute('aria-expanded', 'true');
  }
  function callar() { clearTimeout(reloj); q('guia-g').hidden = true; q('guia-b').setAttribute('aria-expanded', 'false'); }
  function mostrar() {
    const c = lista[i], x = donde(c); if (!x) return;
    if (c.tocar) { callar(); return x.click(); }
    const suave = matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth';
    x.scrollIntoView({ behavior: suave, block: 'center' });
    x.classList.add('guia-foco'); setTimeout(() => x.classList.remove('guia-foco'), 2600);
  }
  /** Cambiaste de pestaña: prepara los consejos y, si hoy todavía no habló acá, saluda con el primero. */
  function ver(v, consejos) {
    armar();
    const misma = v === vista;
    vista = v; lista = (consejos || []).filter(Boolean); el.hidden = !lista.length;
    if (!misma) { i = 0; callar(); } else { i = Math.min(i, Math.max(0, lista.length - 1)); if (!q('guia-g').hidden) return; }
    if (!lista.length) return;
    const nueva = (mem.vistos || {})[v] !== hoy();
    q('guia-b').classList.toggle('nuevo', nueva && !!mem.callado);
    if (!nueva || mem.callado) return;
    mem.vistos = Object.assign({}, mem.vistos, { [v]: hoy() }); recordar();
    clearTimeout(reloj); reloj = setTimeout(() => { hablar(); reloj = setTimeout(callar, 14000); }, 900);
  }
  const deTab = t => t === 'prospeccion' ? (adentro ? ver(adentro.vista, adentro.consejos) : ver('pin', CONSEJOS.pin())) : ver(t, (CONSEJOS[t] || (() => []))());

  // Prospección avisa qué se está viendo adentro
  document.addEventListener('guia', e => {
    adentro = e.detail && e.detail.vista ? e.detail : null;
    const t = document.querySelector('.admin-tabs .tab.active');
    if (!t || t.dataset.tab === 'prospeccion') deTab('prospeccion');
  });
  document.addEventListener('DOMContentLoaded', () => {
    const panel = document.getElementById('admin-view'); if (!panel) return;
    const activa = () => (document.querySelector('.admin-tabs .tab.active') || { dataset: {} }).dataset.tab;
    document.querySelectorAll('.admin-tabs .tab').forEach(t => t.addEventListener('click', () => setTimeout(() => deTab(t.dataset.tab), 0)));
    const revisar = () => { if (panel.style.display !== 'none') setTimeout(() => deTab(activa()), 1200); else if (el) el.hidden = true; };  // espera a que carguen los productos
    new MutationObserver(revisar).observe(panel, { attributes: true, attributeFilter: ['style'] });
    revisar();
  });
})();
