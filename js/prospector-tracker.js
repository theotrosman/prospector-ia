/* ===== Prospector IA — tracker para TU sitio web =====
   Pegalo en las páginas de tu web (antes de </body>):

   <script src="https://TU-PROYECTO.vercel.app/js/prospector-tracker.js"
           data-supabase-url="https://xxxx.supabase.co"
           data-supabase-key="sb_publishable_..."        (la clave PÚBLICA, nunca la secreta)
           data-whatsapp="5491100000000"
           defer></script>

   Qué hace:
   - Links de los mails (?m=<empresa>&c=<campaña>): registra el click y limpia la URL.
   - Botón de WhatsApp del mail (?wa=1&wt=<texto>): registra la consulta y abre WhatsApp.
   - Páginas de producto (<body data-product-id="123"> o ?id=123): registra la vista.
   - Clicks a cualquier link de WhatsApp de la página.
   Todo va a la tabla analytics_events (ver supabase/schema.sql). No guarda datos personales. */
(function () {
  'use strict';
  var me = document.currentScript || document.querySelector('script[data-supabase-url]');
  if (!me) return;
  var URL_ = (me.getAttribute('data-supabase-url') || '').replace(/\/$/, '');
  var KEY = me.getAttribute('data-supabase-key') || '';
  var WA = (me.getAttribute('data-whatsapp') || '').replace(/\D/g, '');
  if (!URL_ || !KEY) return;
  if (/^(localhost|127\.0\.0\.1)$/.test(location.hostname)) return;
  if (/bot|crawl|spider|slurp|preview|headless/i.test(navigator.userAgent || '')) return;

  function id() { try { return crypto.randomUUID(); } catch (_) { return 'x' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10); } }
  function keep(storage, k) { try { var v = storage.getItem(k); if (!v) { v = id(); storage.setItem(k, v); } return v; } catch (_) { return id(); } }
  var SID = keep(sessionStorage, 'pr_sid'), VID = keep(localStorage, 'pr_vid');
  var device = /Mobi|Android|iPhone/i.test(navigator.userAgent) ? 'mobile' : 'desktop';

  function send(rows) {
    try {
      fetch(URL_ + '/rest/v1/analytics_events', {
        method: 'POST', keepalive: true,
        headers: { 'Content-Type': 'application/json', apikey: KEY, Authorization: 'Bearer ' + KEY, Prefer: 'return=minimal' },
        body: JSON.stringify(rows),
      }).catch(function () {});
    } catch (_) {}
  }
  function row(type, productId, meta) {
    return { session_id: SID, visitor_id: VID, type: type, path: location.pathname.slice(0, 120), product_id: productId || null, meta: meta || {} };
  }

  var q = new URLSearchParams(location.search);
  var lead = (q.get('m') || '').slice(0, 80), camp = (q.get('c') || '').slice(0, 60);
  var pid = Number(document.body && document.body.getAttribute('data-product-id')) || Number(q.get('id')) || null;

  if (lead && q.get('wa') === '1') {
    var prods = (q.get('wp') || '').split(',').map(Number).filter(Boolean).slice(0, 20);
    send([row('mail_click', null, { lead: lead, campaign: camp, landing: 'whatsapp', action: 'whatsapp', device: device }),
          row('whatsapp_click', prods[0] || null, { where: 'mail', lead: lead, campaign: camp, products: prods })]);
    document.documentElement.style.visibility = 'hidden';
    location.replace('https://wa.me/' + WA + '?text=' + encodeURIComponent((q.get('wt') || 'Hola! Recibí su mail y quiero consultar.').slice(0, 900)));
    return;
  }
  var rows = [];
  if (lead) {
    rows.push(row('mail_click', pid, { lead: lead, campaign: camp, landing: location.pathname, device: device }));
    q.delete('m'); q.delete('c');
    var qs = q.toString();
    history.replaceState(history.state, '', location.pathname + (qs ? '?' + qs : '') + location.hash);
  }
  if (pid) rows.push(row('product_view', pid, { device: device }));
  if (rows.length) send(rows);
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href*="wa.me"],a[href*="api.whatsapp.com"]');
    if (a) send([row('whatsapp_click', pid, { where: location.pathname })]);
  }, true);
})();
