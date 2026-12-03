(() => {
  // Only activate inside Google Account widget iframes embedded by gemini.google.com
  const isGeminiHosted =
    (location.search && location.search.includes('gemini.google.com')) ||
    (document.referrer && document.referrer.includes('gemini.google.com'));
  if (!isGeminiHosted) return;

  function parseDarkNeutral(bg) {
    if (!bg || bg === 'transparent' || bg === 'rgba(0, 0, 0, 0)') return false;
    const m = bg.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m) return false;
    const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
    return a > 0.72 && r < 66 && g < 66 && b < 76 && Math.abs(b - r) < 18;
  }

  function scanPopup() {
    if (!document.documentElement.classList.contains('hakimi-ogs-on') || !document.body) return;
    const vw = window.innerWidth || 400;
    const nodes = document.body.querySelectorAll('div, section, a, button, li, ul, span');
    for (let i = 0; i < nodes.length; i++) {
      const el = nodes[i];
      if (el.hasAttribute('data-hk-ogs')) continue;
      const r = el.getBoundingClientRect();
      if (r.width < 18 || r.height < 18) continue;
      const st = getComputedStyle(el);
      if (!parseDarkNeutral(st.backgroundColor)) continue;

      // Full-bleed outer wrapper -> let starry gradient body show through
      if (r.width >= vw - 8 && r.height >= (window.innerHeight || 500) - 8) {
        el.style.setProperty('background', 'transparent', 'important');
        el.style.setProperty('background-color', 'transparent', 'important');
        continue;
      }

      // Small circular neutral icon badges (^ arrow, + icon, edit pencil)
      if (r.width >= 20 && r.width <= 46 && r.height >= 20 && r.height <= 46 && Math.abs(r.width - r.height) <= 6) {
        el.setAttribute('data-hk-ogs', 'icon');
        continue;
      }

      if (r.width < 120 || r.height < 36) continue;
      const rad = parseFloat(st.borderRadius) || 0;
      const isRow = el.tagName === 'A' || el.tagName === 'BUTTON' || el.tagName === 'LI' || r.height <= 68;
      if (rad >= 8 || isRow) {
        el.setAttribute('data-hk-ogs', isRow ? 'row' : 'panel');
      }
    }
  }

  let scanTimer = null;
  function scheduleScan() {
    if (scanTimer) return;
    scanTimer = setTimeout(() => {
      scanTimer = null;
      requestAnimationFrame(scanPopup);
    }, 100);
  }

  function applyState(on) {
    document.documentElement.classList.toggle('hakimi-ogs-on', Boolean(on));
    if (on) scheduleScan();
  }

  try {
    chrome.storage.local.get(['hakimiEnabled'], (res) => {
      const on = typeof res.hakimiEnabled === 'boolean' ? res.hakimiEnabled : true;
      applyState(on);
    });
    chrome.storage.onChanged.addListener((changes, area) => {
      if (area === 'local' && changes.hakimiEnabled) {
        applyState(Boolean(changes.hakimiEnabled.newValue));
      }
    });
  } catch (_) {
    applyState(true);
  }

  function startObserver() {
    if (!document.body) return;
    scheduleScan();
    const mo = new MutationObserver(() => scheduleScan());
    mo.observe(document.body, { childList: true, subtree: true });
  }

  if (document.body) startObserver();
  else document.addEventListener('DOMContentLoaded', startObserver, { once: true });
})();
