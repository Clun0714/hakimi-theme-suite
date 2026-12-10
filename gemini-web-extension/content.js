(() => {
  if (window !== window.top) return;

  const STORAGE_KEY = 'hakimi_gemini_star_theme_v1';
  const PERF_STORAGE_KEY = 'hakimi_gemini_perf_mode_v1';
  const SVG = window.__HAKIMI_GEMINI_SVG__ || {};
  const OWN_IDS = new Set(['hakimi-theme-stage', 'hakimi-theme-toggle', 'hakimi-perf-toggle']);
  const SKIP_ROLES = new Set(['dialog', 'alertdialog', 'menu', 'menubar', 'listbox', 'tooltip', 'combobox']);

  let stageEl = null;
  let starsCanvasEl = null;
  let lastStarKey = '';
  let layoutRO = null;
  let roTargets = new Set();
  let scanTimer = null;
  let geoTrackToken = 0;
  let nativeBodyHadLight = false;
  let nativeBodyHadDark = false;
  let capturedNativeBody = false;

  const lastStageLayout = { left: -1, top: -1, width: -1, height: -1 };

  function assetUrl(name) {
    try {
      if (typeof chrome !== 'undefined' && chrome.runtime && chrome.runtime.getURL) {
        return chrome.runtime.getURL('assets/' + name + '.webp');
      }
    } catch (_) {}
    return 'assets/' + name + '.webp';
  }

  function readSavedEnabled() {
    try {
      const v = localStorage.getItem(STORAGE_KEY);
      return v !== '0';
    } catch (_) {
      return true;
    }
  }

  function readSavedPerfMode() {
    try {
      return localStorage.getItem(PERF_STORAGE_KEY) === '1';
    } catch (_) {
      return false;
    }
  }

  // Pre-paint anti-flash: activate dark velvet & perf mode immediately at document_start
  if (document.documentElement) {
    if (readSavedEnabled()) document.documentElement.classList.add('hakimi-theme-on');
    if (readSavedPerfMode()) document.documentElement.classList.add('hakimi-perf-mode');
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function drawStar4(ctx, x, y, r, col, thin = 0.28) {
    ctx.beginPath();
    for (let k = 0; k < 8; k++) {
      const ang = (Math.PI / 2) * Math.floor(k / 2) + (k % 2 ? Math.PI / 4 : 0) - Math.PI / 2;
      const rr = k % 2 === 0 ? r : r * thin;
      const px = x + rr * Math.cos(ang);
      const py = y + rr * Math.sin(ang);
      if (k === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fillStyle = col;
    ctx.fill();
  }

  // Native HiDPI DPR renderer: 45-deg diamond trellis + 2,600 Milky-Way stars + cat constellation + crescent moon
  function renderCrispStarfield(stageW, stageH) {
    if (!document.documentElement.classList.contains('hakimi-theme-on')) return;
    if (!starsCanvasEl || stageW < 10 || stageH < 10) return;

    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    const key = stageW + 'x' + stageH + '@' + dpr;
    if (key === lastStarKey) return;
    lastStarKey = key;

    const pw = Math.round(stageW * dpr);
    const ph = Math.round(stageH * dpr);
    starsCanvasEl.width = pw;
    starsCanvasEl.height = ph;

    const ctx = starsCanvasEl.getContext('2d');
    if (!ctx) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, pw, ph);

    const W = 1600;
    const H = 1000;
    const scale = Math.max(pw / W, ph / H);
    const offX = (pw - W * scale) * 0.5;
    const offY = (ph - H * scale) * 0.5;

    ctx.save();
    ctx.translate(offX, offY);
    ctx.scale(scale, scale);

    // 1. Feather-light 45-deg diamond trellis with radial center fade-out
    const trCv = document.createElement('canvas');
    trCv.width = pw;
    trCv.height = ph;
    const tctx = trCv.getContext('2d');
    if (tctx) {
      tctx.translate(offX, offY);
      tctx.scale(scale, scale);
      const step = 70;
      tctx.strokeStyle = 'rgba(143, 139, 232, 0.068)';
      tctx.lineWidth = 0.55 / Math.max(1, scale * 0.55);
      tctx.beginPath();
      for (let k = -H; k <= W + H; k += step) {
        tctx.moveTo(k, 0);
        tctx.lineTo(k + H, H);
        tctx.moveTo(k, 0);
        tctx.lineTo(k - H, H);
      }
      tctx.stroke();
      tctx.fillStyle = 'rgba(237, 213, 162, 0.13)';
      for (let i = 0; i <= Math.floor(W / step) + 1; i++) {
        for (let j = 0; j <= Math.floor(H / step) + 1; j++) {
          for (const [ox, oy] of [[0, 0], [step / 2, step / 2]]) {
            tctx.beginPath();
            tctx.arc(i * step + ox, j * step + oy, 1.15, 0, Math.PI * 2);
            tctx.fill();
          }
        }
      }
      tctx.globalCompositeOperation = 'destination-out';
      const mg = tctx.createRadialGradient(704, 470, 120, 704, 470, 590);
      mg.addColorStop(0, 'rgba(0,0,0,1)');
      mg.addColorStop(0.42, 'rgba(0,0,0,0.88)');
      mg.addColorStop(1, 'rgba(0,0,0,0)');
      tctx.fillStyle = mg;
      tctx.fillRect(-200, -200, W + 400, H + 400);
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.drawImage(trCv, 0, 0);
      ctx.restore();
    }

    // 2. 2,600 crisp Milky-Way stardust particles
    const rand = mulberry32(7);
    const gauss = () => {
      const u = Math.max(1e-7, rand());
      const v = rand();
      return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
    };
    const ax = 90, ay = 70, bx = 1351, by = 503;
    const dist = Math.hypot(bx - ax, by - ay);
    const ux = (bx - ax) / dist;
    const uy = (by - ay) / dist;
    const nx = -uy;
    const ny = ux;
    const cols = [[243, 230, 200], [143, 139, 232], [237, 213, 162], [232, 150, 220]];
    const radii = [0.55, 0.65, 0.85, 1.05, 1.4];

    for (let i = 0; i < 2600; i++) {
      const s = Math.pow(rand(), 0.8);
      const off = gauss() * 55 * (0.6 + 0.6 * Math.sin(s * Math.PI));
      const x = ax + ux * dist * s + nx * off;
      const y = ay + uy * dist * s + ny * off;
      if (x < 0 || x > W || y < 0 || y > H) continue;
      if (x > 430 && x < 1170 && y > 110 && y < 860 && rand() < 0.75) continue;
      const r = radii[Math.floor(rand() * radii.length)];
      const c = cols[Math.floor(rand() * cols.length)];
      const al = (60 + rand() * 140) / 255;
      ctx.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${al.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }

    // 3. 260 scattered crisp micro-stars + 22 jewel-bright 4-point stars
    const sr = [0.65, 0.85, 1.15];
    for (let i = 0; i < 260; i++) {
      const x = rand() * W;
      const y = rand() * H;
      const r = sr[Math.floor(rand() * sr.length)];
      const al = (75 + rand() * 135) / 255;
      ctx.fillStyle = `rgba(243,230,200,${al.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }
    const starCols = ['rgba(237,213,162,0.88)', 'rgba(243,230,200,0.88)', 'rgba(232,150,220,0.86)'];
    for (let i = 0; i < 22; i++) {
      const x = 40 + rand() * (W - 80);
      const y = 40 + rand() * (H - 80);
      const r = 4.2 + rand() * 5.0;
      drawStar4(ctx, x, y, r, starCols[Math.floor(rand() * starCols.length)], 0.28);
    }

    // 4. Crisp cat-head constellation
    const ox = 195, oy = 152, csc = 0.90;
    const cat = [
      [0, 60], [8, 0], [45, 38], [95, 38], [132, 0], [140, 60], [125, 110], [70, 135], [15, 110],
    ].map(([x, y]) => [ox + x * csc, oy + y * csc]);
    ctx.strokeStyle = 'rgba(243,230,200,0.47)';
    ctx.lineWidth = 0.95;
    ctx.beginPath();
    cat.forEach(([x, y], idx) => (idx === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y)));
    ctx.closePath();
    ctx.stroke();
    for (const [x, y] of cat) drawStar4(ctx, x, y, 7.8, 'rgba(243,230,200,0.95)', 0.28);
    drawStar4(ctx, ox + 48 * csc, oy + 78 * csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, ox + 92 * csc, oy + 78 * csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);

    // 5. Crisp crescent moon + twin companion stars
    const mc = document.createElement('canvas');
    mc.width = 120;
    mc.height = 120;
    const mctx = mc.getContext('2d');
    if (mctx) {
      mctx.fillStyle = 'rgba(243,230,200,0.88)';
      mctx.beginPath();
      mctx.arc(60, 60, 22, 0, Math.PI * 2);
      mctx.fill();
      mctx.globalCompositeOperation = 'destination-out';
      mctx.beginPath();
      mctx.arc(70, 50, 19, 0, Math.PI * 2);
      mctx.fill();
      ctx.drawImage(mc, 1150 - 60, 150 - 60);
    }
    drawStar4(ctx, 1134, 124, 6.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, 1168, 174, 4.0, 'rgba(232,150,220,0.88)', 0.28);

    ctx.restore();
  }

  function parseOpaqueNeutralBg(bgStr) {
    if (!bgStr || bgStr === 'transparent' || bgStr === 'rgba(0, 0, 0, 0)') return false;
    const m = bgStr.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m) return false;
    const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
    if (a <= 0.72) return false;
    // Neutral dark (Gemini dark theme: #000, #131314, #1e1f20, #282a2c)
    if (r < 64 && g < 64 && b < 74 && Math.abs(b - r) < 18) return true;
    // Star-Orbit indigo surface tokens (--gem-sys-color--surface-container -> #13122b / #171534)
    if (r < 54 && g < 54 && b < 92 && b >= r) return true;
    // Neutral light (if Gemini Web is currently set to light mode)
    if (r > 232 && g > 232 && b > 232 && Math.max(r, g, b) - Math.min(r, g, b) <= 14) return true;
    return false;
  }

  function isFullscreenModal(el, vw, vh) {
    let cur = el;
    while (cur && cur !== document.body) {
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role === 'dialog' || role === 'alertdialog' || (cur.getAttribute && cur.getAttribute('aria-modal') === 'true')) {
        return true;
      }
      if (cur.classList && (cur.classList.contains('cdk-overlay-pane') || cur.classList.contains('cdk-overlay-container'))) {
        const r = cur.getBoundingClientRect();
        if (r.width >= vw * 0.45 && r.height >= vh * 0.45) return true;
      }
      cur = cur.parentElement;
    }
    return false;
  }

  function isInsideOverlay(el) {
    let cur = el;
    while (cur && cur !== document.body) {
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role && SKIP_ROLES.has(role)) return true;
      if (cur.classList && (cur.classList.contains('cdk-overlay-pane') || cur.classList.contains('mat-mdc-menu-panel'))) {
        return true;
      }
      cur = cur.parentElement;
    }
    return false;
  }

  function isVisibleRect(el) {
    if (!el || el.nodeType !== 1 || !el.isConnected) return null;
    const r = el.getBoundingClientRect();
    if (r.width <= 0 || r.height <= 0) return null;
    const st = getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) return null;
    return r;
  }

  function isFullscreenDocumentOrCardActive() {
    if (document.fullscreenElement || document.webkitFullscreenElement) return true;
    if (!document.body) return false;

    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    let sidebarRight = 0;
    const sideCands = document.querySelectorAll('bard-sidenav, mat-sidenav, [data-test-id="side-nav"], side-navigation-content');
    for (const el of sideCands) {
      const r = isVisibleRect(el);
      if (r && r.width >= 48 && r.width <= vw * 0.42 && r.height >= vh * 0.5 && r.left <= 16 && r.right > 40) {
        sidebarRight = Math.max(sidebarRight, Math.round(r.right));
      }
    }
    const availW = Math.max(320, vw - sidebarRight);

    // Signal 1: Fullscreen Immersive / Canvas / Document / Artifact Panel
    const immSel = 'immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, canvas-panel, artifact-panel, response-canvas, [data-test-id*="immersive"], [data-test-id*="canvas-panel"], [class*="immersive-panel" i]';
    const immNodes = document.querySelectorAll(immSel);
    for (const el of immNodes) {
      const r = isVisibleRect(el);
      if (r && r.width >= Math.max(vw * 0.58, availW * 0.68) && r.height >= vh * 0.55) {
        return true;
      }
    }

    // Signal 2: Fullscreen / Expanded Card, Dialog, or Lightbox Overlay
    const dlgSel = '[role="dialog"], [role="alertdialog"], [aria-modal="true"], mat-dialog-container, .mat-mdc-dialog-container, .cdk-overlay-pane';
    const dlgNodes = document.querySelectorAll(dlgSel);
    for (const el of dlgNodes) {
      const r = isVisibleRect(el);
      if (r && r.width >= vw * 0.52 && r.height >= vh * 0.52) {
        return true;
      }
    }

    // Signal 3: Tag-agnostic fallback when no main composer is visible (skip Settings/Gem routes)
    if (/\/(settings|saved-info|extensions|apps|scheduled|updates|public-links|usage|gem|personal)/i.test(location.pathname || '')) {
      return false;
    }
    let hasMainComposer = false;
    const composers = document.querySelectorAll('rich-textarea, [contenteditable="true"][role="textbox"], [data-hk-surface="composer"]');
    for (const cp of composers) {
      const r = isVisibleRect(cp);
      if (r && r.width >= 120 && r.height >= 20) {
        hasMainComposer = true;
        break;
      }
    }
    if (!hasMainComposer) {
      let hasDocSurface = false;
      const docCands = document.querySelectorAll('iframe, [data-test-id*="canvas"], [data-test-id*="artifact"], [data-test-id*="document"], [class*="canvas" i], [class*="artifact" i], [class*="card-view" i], [class*="document" i], section, main, article');
      for (const el of docCands) {
        if (OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el))) continue;
        const r = isVisibleRect(el);
        if (!r) continue;
        const isSectionTag = el.tagName === 'SECTION' || el.tagName === 'MAIN' || el.tagName === 'ARTICLE';
        if (isSectionTag) {
          if (r.width >= availW * 0.68 && r.height >= vh * 0.58 && r.top <= 96) {
            hasDocSurface = true;
            break;
          }
        } else if (r.width >= availW * 0.52 && r.height >= vh * 0.45) {
          hasDocSurface = true;
          break;
        }
      }
      if (hasDocSurface) {
        let topBtnCount = 0;
        let hasDocToolbarAction = false;
        const btns = document.body.querySelectorAll('button, a, [role="button"]');
        for (const b of btns) {
          if (OWN_IDS.has(b.id) || (stageEl && stageEl.contains(b))) continue;
          const r = isVisibleRect(b);
          if (!r) continue;
          if (r.top <= 76 && r.right >= vw - 480 && r.width >= 20 && r.width <= 180 && r.height >= 20 && r.height <= 52) {
            topBtnCount++;
            const label = `${b.getAttribute('aria-label') || ''} ${b.getAttribute('title') || ''} ${b.textContent || ''}`;
            if (/导出|export|退出全屏|exit full|关闭|close|分享|share|代码|预览|preview/i.test(label)) {
              hasDocToolbarAction = true;
              break;
            }
          }
        }
        if (hasDocToolbarAction || topBtnCount >= 3) {
          return true;
        }
      }
    }
    return false;
  }

  function syncFullscreenControlsVisibility() {
    if (!document.documentElement) return false;
    const hide = isFullscreenDocumentOrCardActive();
    document.documentElement.classList.toggle('hakimi-hide-top-controls', hide);
    return hide;
  }

  function measureGeminiStageBounds() {
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    let sidebarRight = 0;
    let topChromeBottom = 0;
    let rightPaneLeft = vw;
    const observed = [];

    // 1. Left sidebar (bard-sidenav / mat-sidenav / nav / aside)
    const sideCands = document.querySelectorAll('bard-sidenav, mat-sidenav, [data-test-id="side-nav"], side-navigation-content');
    for (const el of sideCands) {
      const r = el.getBoundingClientRect();
      if (r.width >= 48 && r.width <= vw * 0.42 && r.height >= vh * 0.5 && r.left <= 16 && r.right > 40) {
        sidebarRight = Math.max(sidebarRight, Math.round(r.right));
        observed.push(el);
      }
    }

    // 2. Right immersive/Canvas/artifact pane
    const paneCands = document.querySelectorAll('immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, canvas-panel, artifact-panel, [data-test-id*="immersive"]');
    for (const el of paneCands) {
      const r = el.getBoundingClientRect();
      if (r.width >= 200 && r.height >= vh * 0.45) {
        if (r.left > sidebarRight + 180 && r.left < vw - 100) {
          rightPaneLeft = Math.min(rightPaneLeft, Math.round(r.left));
        }
        observed.push(el);
      }
    }

    // 3. Top bar: align stage neatly right below Gemini's header bar so frame & pendants aren't clipped
    const hdr = document.querySelector('top-bar-actions, header[role="banner"], header');
    if (hdr) {
      const hr = hdr.getBoundingClientRect();
      if (hr.top <= 4 && hr.height >= 36 && hr.height <= 80 && hr.width >= vw * 0.4) {
        topChromeBottom = Math.round(hr.bottom);
        observed.push(hdr);
      }
    }

    const stageLeft = Math.max(0, Math.min(vw - 240, sidebarRight));
    const stageTop = Math.max(0, Math.min(80, topChromeBottom));
    const stageRight = Math.max(stageLeft + 240, Math.min(vw, rightPaneLeft));
    return {
      left: stageLeft,
      top: stageTop,
      width: Math.max(240, stageRight - stageLeft),
      height: Math.max(240, vh - stageTop),
      observed,
    };
  }

  function syncLayoutObserver(targets) {
    if (typeof ResizeObserver !== 'function') return;
    if (!layoutRO) {
      layoutRO = new ResizeObserver(() => {
        syncStageGeometry(false);
        startGeometryTrack(350);
      });
    }
    const next = new Set(targets.filter(Boolean));
    roTargets.forEach((el) => {
      if (!next.has(el)) {
        try { layoutRO.unobserve(el); } catch (_) {}
      }
    });
    next.forEach((el) => {
      if (!roTargets.has(el)) {
        try { layoutRO.observe(el); } catch (_) {}
      }
    });
    roTargets = next;
  }

  function syncStageGeometry(runStarfield) {
    syncFullscreenControlsVisibility();
    if (!stageEl || !document.documentElement.classList.contains('hakimi-theme-on')) return;
    const b = measureGeminiStageBounds();
    const changed = (
      b.left !== lastStageLayout.left ||
      b.top !== lastStageLayout.top ||
      b.width !== lastStageLayout.width ||
      b.height !== lastStageLayout.height
    );
    if (changed) {
      stageEl.style.left = b.left + 'px';
      stageEl.style.top = b.top + 'px';
      stageEl.style.width = b.width + 'px';
      stageEl.style.height = b.height + 'px';
      lastStageLayout.left = b.left;
      lastStageLayout.top = b.top;
      lastStageLayout.width = b.width;
      lastStageLayout.height = b.height;
    }
    if (runStarfield) renderCrispStarfield(b.width, b.height);
    syncLayoutObserver(b.observed);
  }

  function startGeometryTrack(durationMs) {
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    const token = ++geoTrackToken;
    const deadline = performance.now() + Math.min(500, Math.max(140, durationMs || 350));
    const step = () => {
      if (token !== geoTrackToken) return;
      syncStageGeometry(false);
      if (performance.now() >= deadline) {
        syncStageGeometry(true);
        return;
      }
      requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }

  function scanAndTagSurfaces() {
    syncFullscreenControlsVisibility();
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl || !document.body) return;
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;

    // Ensure main app root stays layered above stage
    const appRoot = document.querySelector('chat-app') || document.body.firstElementChild;
    if (appRoot && !OWN_IDS.has(appRoot.id) && appRoot.getAttribute('data-hk-app-root') !== '1') {
      appRoot.setAttribute('data-hk-app-root', '1');
    }

    const isSettingsLikePage = (
      !document.querySelector('rich-textarea, [contenteditable="true"], [role="textbox"]') ||
      /\/(settings|saved-info|extensions|apps|scheduled|updates|public-links|usage|gem|personal)/i.test(location.pathname || '')
    );

    // Geometric fallback tagging for opaque neutral containers (sidebar, stage, settings/usage cards, chips)
    const sel = isSettingsLikePage
      ? 'div, main, section, aside, nav, article, a, button, li, span, mat-card, mat-list-item, [role="button"], [role="listitem"], [tabindex="0"], [class*="card" i], [class*="item" i], [class*="row" i], chat-window, mat-sidenav-content, input-container'
      : 'div, main, section, aside, nav, article, a, button, li, mat-card, [role="button"], chat-window, mat-sidenav-content, input-container';
    const nodes = document.body.querySelectorAll(sel);
    for (let i = 0; i < nodes.length; i++) {
      const el = nodes[i];
      if (OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      // Already tagged -> skip immediately to prevent any re-tag churn or backdrop-filter flicker
      const curSurf = el.getAttribute('data-hk-surface');
      if (curSurf) continue;
      if (isFullscreenModal(el, vw, vh) || isInsideOverlay(el)) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width < 24 || rect.height < 16) continue;
      const st = getComputedStyle(el);
      const isSpan = el.tagName === 'SPAN';
      if (st.display === 'inline' && !isSpan) continue;

      if (!isSpan && rect.width >= vw * 0.2 && rect.height <= 160 && st.backgroundImage && st.backgroundImage.includes('gradient')) {
        el.setAttribute('data-hk-surface', 'fade');
        continue;
      }

      const isOpaqueBg = parseOpaqueNeutralBg(st.backgroundColor);

      if (!isSpan && isOpaqueBg && rect.left <= 16 && rect.width >= 56 && rect.width <= vw * 0.42 && rect.height >= vh * 0.55 && rect.right < vw - 180) {
        if (!el.querySelector('textarea, [contenteditable="true"]')) {
          el.setAttribute('data-hk-surface', 'sidebar');
          continue;
        }
      }
      // Measure all 4 corners early so we can distinguish full-width sharp stage wrappers from rounded cards
      const rad = Math.max(
        parseFloat(st.borderTopLeftRadius) || 0,
        parseFloat(st.borderTopRightRadius) || 0,
        parseFloat(st.borderBottomLeftRadius) || 0,
        parseFloat(st.borderBottomRightRadius) || 0,
        parseFloat(st.borderRadius) || 0
      );

      const isFullMainWidthStage = (rect.right >= vw - 24 && rect.width >= vw * 0.52 && rad <= 4 && rect.height >= 120);
      if (
        !isSpan &&
        isOpaqueBg &&
        !el.closest('immersive-panel, code-immersive-panel, extended-response-panel, [data-hk-surface="pane"]') &&
        (
          (rect.height >= vh * 0.48 && rect.width >= 320 && (rect.left >= 40 || rect.width >= vw * 0.55)) ||
          isFullMainWidthStage
        )
      ) {
        el.setAttribute('data-hk-surface', 'stage');
        continue;
      }

      // Skip elements inside left sidebar, composer, or chat message prose
      if (el.closest('[data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, [data-hk-surface="composer"], model-response, user-query, message-content')) continue;

      if (!isSpan) {
        const isInteractive = el.tagName === 'A' || el.tagName === 'BUTTON' || el.getAttribute('role') === 'button' || el.getAttribute('tabindex') === '0' || st.cursor === 'pointer';
        const hasBorder = parseFloat(st.borderTopWidth) > 0 && st.borderTopColor !== 'rgba(0, 0, 0, 0)';
        const padX = Math.max(parseFloat(st.paddingLeft) || 0, parseFloat(st.paddingRight) || 0);

        // Settings / usage / promo / interactive preference row cards
        const isOpaqueCard = isOpaqueBg && (rad >= 8 || (isSettingsLikePage && rad >= 4)) && rect.width >= 200 && rect.width <= vw * 0.88 && rect.height >= 44 && rect.height <= 420;
        const isInteractiveCard = (
          isSettingsLikePage &&
          isInteractive &&
          rect.width >= 260 &&
          rect.width <= vw * 0.88 &&
          rect.height >= 52 &&
          rect.height <= 280 &&
          Boolean(el.textContent && el.textContent.trim().length >= 4)
        );
        const isSettingsItemRow = (
          isSettingsLikePage &&
          rect.width >= 260 &&
          rect.width <= vw * 0.88 &&
          rect.height >= 56 &&
          rect.height <= 320 &&
          (hasBorder || rad >= 10 || padX >= 12) &&
          Boolean(el.querySelector('a, button, mat-slide-toggle, [role="switch"], [role="button"], [role="radio"], [role="checkbox"], input[type="checkbox"], mat-icon, svg')) &&
          Boolean(el.textContent && el.textContent.trim().length >= 6)
        );

        if (
          (isOpaqueCard || isInteractiveCard || isSettingsItemRow) &&
          rect.top >= 44 &&
          !el.querySelector('[data-hk-surface="composer"], textarea, [contenteditable="true"], [role="textbox"]') &&
          !el.querySelector('[data-hk-surface="card"]') &&
          !el.parentElement?.closest('[data-hk-surface="card"]')
        ) {
          el.setAttribute('data-hk-surface', 'card');
          if (padX < 8) {
            const fc = el.firstElementChild;
            const childPad = fc ? (parseFloat(getComputedStyle(fc).paddingLeft) || 0) : 0;
            if (childPad < 8) el.setAttribute('data-hk-card-pad', '1');
          }
          continue;
        }
      }

      // Small neutral pill badges (e.g. "PRO" badge, mode chips)
      if (
        isOpaqueBg &&
        rad >= 4 &&
        rect.width >= 24 &&
        rect.width <= 140 &&
        rect.height >= 16 &&
        rect.height <= 38 &&
        rect.top >= 20 &&
        Math.abs(rect.width - rect.height) > 4 &&
        !el.parentElement?.closest('[data-hk-surface="card"], [data-hk-surface="chip"]')
      ) {
        el.setAttribute('data-hk-surface', 'chip');
      }
    }

    // On settings pages, propagate card styling to same-width peer rows beside any detected card (e.g. "每周限额" beside "当前用量", or siblings of "记忆")
    if (isSettingsLikePage) {
      const detectedCards = document.body.querySelectorAll('[data-hk-surface="card"]');
      for (let i = 0; i < detectedCards.length; i++) {
        const card = detectedCards[i];
        const cr = card.getBoundingClientRect();
        if (cr.width < 260 || cr.height < 48) continue;
        let listNode = card.parentElement;
        for (let up = 0; up < 2 && listNode && listNode !== document.body; up++, listNode = listNode.parentElement) {
          if (listNode.children.length < 2) continue;
          for (let k = 0; k < listNode.children.length; k++) {
            const sib = listNode.children[k];
            if (sib === card || sib.contains(card) || OWN_IDS.has(sib.id)) continue;
            let target = sib;
            for (let d = 0; d < 2 && target && getComputedStyle(target).display === 'inline' && target.firstElementChild; d++) {
              target = target.firstElementChild;
            }
            if (!target || target.getAttribute('data-hk-surface') === 'card' || target.querySelector('[data-hk-surface="card"]')) continue;
            const sr = target.getBoundingClientRect();
            const tst = getComputedStyle(target);
            const isPeerSurface = parseOpaqueNeutralBg(tst.backgroundColor) || Boolean(target.querySelector('a, button, [role="switch"], [role="button"], mat-icon, svg'));
            if (
              isPeerSurface &&
              Math.abs(sr.width - cr.width) <= 32 &&
              sr.height >= 52 &&
              sr.height <= 280 &&
              sr.top >= 44 &&
              target.textContent &&
              target.textContent.trim().length >= 4
            ) {
              target.setAttribute('data-hk-surface', 'card');
              if ((parseFloat(tst.paddingLeft) || 0) < 8) {
                const fc = target.firstElementChild;
                const childPad = fc ? (parseFloat(getComputedStyle(fc).paddingLeft) || 0) : 0;
                if (childPad < 8) target.setAttribute('data-hk-card-pad', '1');
              }
            }
          }
          break;
        }
      }
    }

    // Clear full-size opaque dark gray inner wrappers inside styled cards (e.g. "额外用量") & harmonize custom progress tracks
    const allCards = document.body.querySelectorAll('[data-hk-surface="card"]');
    for (let i = 0; i < allCards.length; i++) {
      const card = allCards[i];
      const cr = card.getBoundingClientRect();
      if (cr.width < 120 || cr.height < 36) continue;
      const kids = card.querySelectorAll('div, a, button, section, mat-list-item, [role="button"]');
      for (let j = 0; j < kids.length; j++) {
        const k = kids[j];
        if (k.hasAttribute('data-hk-surface')) continue;
        const kr = k.getBoundingClientRect();
        const kst = getComputedStyle(k);
        if (!parseOpaqueNeutralBg(kst.backgroundColor)) continue;
        if (kr.width >= cr.width * 0.72 && kr.height >= cr.height * 0.65) {
          k.setAttribute('data-hk-surface', 'card-clear');
        } else if (kr.width >= cr.width * 0.45 && kr.height >= 4 && kr.height <= 14) {
          const dm = kst.backgroundColor && kst.backgroundColor.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
          if (dm && +dm[1] < 72 && +dm[2] < 72 && +dm[3] < 84) {
            k.setAttribute('data-hk-surface', 'progress-track');
          }
        }
      }
    }

    // Tag ONLY the single outermost rounded pill container of Gemini's composer (works on BOTH Home screen & Chat screen)
    const inputs = document.body.querySelectorAll('rich-textarea, textarea, [contenteditable="true"], [role="textbox"]');
    for (const inp of inputs) {
      let best = null;
      let cur = inp.parentElement;
      for (let d = 0; d < 10 && cur && cur !== document.body; d++, cur = cur.parentElement) {
        if (OWN_IDS.has(cur.id) || stageEl.contains(cur)) break;
        const cr = cur.getBoundingClientRect();
        if (cr.width < 240 || cr.width > 1120 || cr.height < 42 || cr.height > 360 || cr.top < 52) continue;
        const cst = getComputedStyle(cur);
        const rad = parseFloat(cst.borderRadius) || 0;
        const hasBg = cst.backgroundColor && cst.backgroundColor !== 'transparent' && cst.backgroundColor !== 'rgba(0, 0, 0, 0)';
        const hasBorder = parseFloat(cst.borderTopWidth) > 0;
        if (rad >= 16 && (hasBg || hasBorder)) {
          best = cur;
        }
      }
      if (best) {
        best.querySelectorAll('[data-hk-surface="composer"]').forEach((el) => el.removeAttribute('data-hk-surface'));
        if (best.getAttribute('data-hk-surface') !== 'composer') {
          best.setAttribute('data-hk-surface', 'composer');
        }
      }
    }

    // Harmonize top-right floating action pills (e.g. "下载应用"), clear any dark wrapper box, & align toggle pill
    let topRightMinLeft = vw - 16;
    let topRightCenterY = 30;
    let topRightPillH = 34;
    let foundTopRightAction = false;
    const topBtns = document.body.querySelectorAll('a, button');
    for (let i = 0; i < topBtns.length; i++) {
      const b = topBtns[i];
      if (OWN_IDS.has(b.id) || stageEl.contains(b)) continue;
      const r = b.getBoundingClientRect();
      if (r.width < 24 || r.width > 220 || r.height < 24 || r.height > 54) continue;
      if (r.top < 2 || r.top > 56 || r.left < vw - 300 || r.right > vw + 2) continue;
      const st = getComputedStyle(b);
      if (st.visibility === 'hidden' || st.display === 'none' || parseFloat(st.opacity) < 0.1) continue;
      foundTopRightAction = true;
      if (r.left < topRightMinLeft) {
        topRightMinLeft = r.left;
        topRightCenterY = r.top + r.height / 2;
        if (r.height >= 28 && r.height <= 42) topRightPillH = Math.round(r.height);
      }
      if (parseOpaqueNeutralBg(st.backgroundColor) && r.width >= 56) {
        if (b.getAttribute('data-hk-surface') !== 'top-pill') {
          b.setAttribute('data-hk-surface', 'top-pill');
        }
      }
      // Clear any opaque rectangular wrapper around these floating top-right buttons
      let par = b.parentElement;
      for (let d = 0; d < 4 && par && par !== document.body; d++, par = par.parentElement) {
        if (OWN_IDS.has(par.id) || stageEl.contains(par)) break;
        const pr = par.getBoundingClientRect();
        if (pr.height <= 76 && pr.width <= 380 && pr.top <= 40 && pr.right >= vw - 24) {
          if (par.getAttribute('data-hk-surface') !== 'top-bar-clear') {
            par.setAttribute('data-hk-surface', 'top-bar-clear');
          }
        }
      }
    }
    const toggleBtn = document.getElementById('hakimi-theme-toggle');
    const perfBtn = document.getElementById('hakimi-perf-toggle');
    if (toggleBtn) {
      const nextH = foundTopRightAction ? (topRightPillH + 'px') : '32px';
      const nextRNum = foundTopRightAction ? Math.max(18, Math.round(vw - topRightMinLeft + 10)) : 24;
      const nextR = nextRNum + 'px';
      const nextT = foundTopRightAction ? (Math.max(6, Math.round(topRightCenterY - topRightPillH / 2)) + 'px') : '15px';
      if (toggleBtn.style.height !== nextH) toggleBtn.style.height = nextH;
      if (toggleBtn.style.right !== nextR) toggleBtn.style.right = nextR;
      if (toggleBtn.style.top !== nextT) toggleBtn.style.top = nextT;
      if (perfBtn) {
        const toggleW = Math.round(toggleBtn.getBoundingClientRect().width) || 98;
        const perfR = (nextRNum + toggleW + 8) + 'px';
        if (perfBtn.style.height !== nextH) perfBtn.style.height = nextH;
        if (perfBtn.style.right !== perfR) perfBtn.style.right = perfR;
        if (perfBtn.style.top !== nextT) perfBtn.style.top = nextT;
      }
    }

    // Harmonize expand fade masks & chevron buttons inside long user message bubbles
    const bubbles = document.body.querySelectorAll('.user-query-bubble-with-background, user-query');
    for (let i = 0; i < bubbles.length; i++) {
      const b = bubbles[i];
      const innerEls = b.querySelectorAll('div, span, button');
      for (let j = 0; j < innerEls.length; j++) {
        const el = innerEls[j];
        if (el.hasAttribute('data-hk-surface')) continue;
        const st = getComputedStyle(el);
        if (st.backgroundImage && st.backgroundImage.includes('gradient')) {
          el.setAttribute('data-hk-surface', 'bubble-fade');
          continue;
        }
        if (el.tagName === 'BUTTON') {
          const r = el.getBoundingClientRect();
          if (r.width >= 20 && r.width <= 54 && r.height >= 20 && r.height <= 54) {
            let hasDarkPill = parseOpaqueNeutralBg(st.backgroundColor);
            if (!hasDarkPill) {
              const innerPill = el.querySelector('span, div, mat-icon');
              if (innerPill && parseOpaqueNeutralBg(getComputedStyle(innerPill).backgroundColor)) {
                hasDarkPill = true;
              }
            }
            if (hasDarkPill || el.hasAttribute('aria-expanded')) {
              el.setAttribute('data-hk-surface', 'bubble-btn');
              // Also check immediate parent wrapper if it holds a dark solid backdrop behind the chevron
              const p = el.parentElement;
              if (p && p !== b && !p.hasAttribute('data-hk-surface')) {
                const pst = getComputedStyle(p);
                if (pst.backgroundImage.includes('gradient') || parseOpaqueNeutralBg(pst.backgroundColor)) {
                  p.setAttribute('data-hk-surface', 'bubble-fade');
                }
              }
            }
          }
        }
      }
    }

    tagOverlayPopups();
    syncStageGeometry(true);
  }

  // Lightweight overlay-only pass for Angular CDK menus, popovers & compact account popups (never scans main page / zero flicker)
  function tagOverlayPopups() {
    syncFullscreenControlsVisibility();
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !document.body) return;
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    const overlays = document.body.querySelectorAll('.cdk-overlay-pane');
    for (let i = 0; i < overlays.length; i++) {
      const pane = overlays[i];
      const pr = pane.getBoundingClientRect();
      if (pr.width < 96 || pr.width > 560 || pr.height < 36 || pr.height > vh * 0.88) continue;
      if (pr.width >= vw * 0.5 && pr.height >= vh * 0.5) continue;

      const isAccount = Boolean(pane.querySelector('img[src*="googleusercontent.com"], [aria-label*="Google"], [aria-label*="账号"], [aria-label*="Account"]'));
      if (isAccount) {
        const inner = pane.querySelector('div, section, mat-card');
        if (inner && !inner.hasAttribute('data-hk-surface')) {
          const ist = getComputedStyle(inner);
          if (parseOpaqueNeutralBg(ist.backgroundColor)) {
            inner.setAttribute('data-hk-surface', 'popup-card');
            inner.querySelectorAll('div, a, button, li').forEach((child) => {
              if (child.hasAttribute('data-hk-surface')) return;
              const cr = child.getBoundingClientRect();
              if (cr.width < 120 || cr.height < 36 || cr.width >= pr.width - 8) return;
              if (parseOpaqueNeutralBg(getComputedStyle(child).backgroundColor)) {
                child.setAttribute('data-hk-surface', 'popup-row');
              }
            });
          }
        }
        continue;
      }

      // Generic dropdown menus (top-right ⋮ menu, sidebar ⋮ menu, model picker, + upload menu, etc.)
      if (pane.querySelector('[data-hk-surface="menu-panel"]')) continue;
      const cands = pane.querySelectorAll('div, section, ul, mat-card, [role="menu"], [role="listbox"]');
      let panel = null;
      for (let j = 0; j < cands.length; j++) {
        const el = cands[j];
        if (el.hasAttribute('data-hk-surface')) continue;
        const r = el.getBoundingClientRect();
        if (r.width < 96 || r.height < 36) continue;
        if (parseOpaqueNeutralBg(getComputedStyle(el).backgroundColor)) {
          panel = el;
          break;
        }
      }
      if (panel) {
        panel.setAttribute('data-hk-surface', 'menu-panel');
        // Clear any nested opaque neutral wrappers inside the menu panel so flat gray doesn't cover the glass
        const innerWraps = panel.querySelectorAll('div, ul');
        for (let k = 0; k < innerWraps.length; k++) {
          const w = innerWraps[k];
          if (w.hasAttribute('data-hk-surface')) continue;
          const wr = w.getBoundingClientRect();
          if (wr.width >= panel.getBoundingClientRect().width - 16 && parseOpaqueNeutralBg(getComputedStyle(w).backgroundColor)) {
            w.setAttribute('data-hk-surface', 'menu-clear');
          }
        }
      }
    }
  }

  function scheduleScan() {
    if (scanTimer) return;
    scanTimer = setTimeout(() => {
      scanTimer = null;
      requestAnimationFrame(scanAndTagSurfaces);
    }, 90);
  }

  function syncBodyDarkMode(on) {
    if (!document.body) return;
    if (!capturedNativeBody) {
      capturedNativeBody = true;
      nativeBodyHadLight = document.body.classList.contains('light-theme');
      nativeBodyHadDark = document.body.classList.contains('dark-theme');
    }
    if (on) {
      document.body.classList.remove('light-theme');
      document.body.classList.add('dark-theme');
    } else {
      if (nativeBodyHadLight) {
        document.body.classList.remove('dark-theme');
        document.body.classList.add('light-theme');
      } else if (!nativeBodyHadDark) {
        document.body.classList.remove('dark-theme');
      }
    }
  }

  let origThemeColor = null;
  function syncPwaThemeColor(on) {
    if (!document.head) return;
    let meta = document.querySelector('meta[name="theme-color"][data-hk-theme="1"]');
    const nativeMeta = document.querySelector('meta[name="theme-color"]:not([data-hk-theme])');
    if (origThemeColor === null && nativeMeta) {
      origThemeColor = nativeMeta.getAttribute('content') || '';
    }
    if (on) {
      if (nativeMeta) nativeMeta.setAttribute('content', '#13122b');
      if (!meta) {
        meta = document.createElement('meta');
        meta.name = 'theme-color';
        meta.setAttribute('data-hk-theme', '1');
        document.head.appendChild(meta);
      }
      meta.setAttribute('content', '#13122b');
    } else {
      if (meta) meta.remove();
      if (nativeMeta && origThemeColor !== null) nativeMeta.setAttribute('content', origThemeColor);
    }
  }

  let isWindowIdle = false;
  function syncSvgSmilAnimations() {
    if (!stageEl) return;
    const pauseAll =
      isWindowIdle ||
      document.documentElement.classList.contains('hakimi-perf-mode') ||
      !document.documentElement.classList.contains('hakimi-theme-on');
    const svgs = stageEl.querySelectorAll('svg');
    for (let i = 0; i < svgs.length; i++) {
      const svg = svgs[i];
      try {
        if (pauseAll) {
          if (typeof svg.pauseAnimations === 'function') svg.pauseAnimations();
        } else {
          if (typeof svg.unpauseAnimations === 'function') svg.unpauseAnimations();
        }
      } catch (_) {}
    }
  }

  function syncWindowIdleState() {
    const nextIdle = Boolean(document.hidden) || (typeof document.hasFocus === 'function' && !document.hasFocus());
    if (nextIdle === isWindowIdle) return;
    isWindowIdle = nextIdle;
    document.documentElement.classList.toggle('hakimi-window-idle', isWindowIdle);
    syncSvgSmilAnimations();
  }

  function setPerfMode(on, fromStorageSync = false) {
    const enabled = Boolean(on);
    document.documentElement.classList.toggle('hakimi-perf-mode', enabled);
    try {
      localStorage.setItem(PERF_STORAGE_KEY, enabled ? '1' : '0');
    } catch (_) {}
    if (!fromStorageSync) {
      try {
        if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
          chrome.storage.local.set({ hakimiPerfMode: enabled });
        }
      } catch (_) {}
    }
    const pBtn = document.getElementById('hakimi-perf-toggle');
    if (pBtn) {
      pBtn.textContent = enabled ? '⚡ 性能' : '✨ 动效';
      pBtn.title = enabled
        ? '当前：⚡ 性能模式（已关闭全部动画、SMIL 与实时毛玻璃，大幅降低 GPU；点击恢复动效）'
        : '当前：✨ 动效模式（点击开启 ⚡ 性能模式以大幅降低 GPU 占用）';
    }
    syncSvgSmilAnimations();
  }

  function setEnabled(on, fromStorageSync = false) {
    document.documentElement.classList.toggle('hakimi-theme-on', on);
    syncBodyDarkMode(on);
    syncPwaThemeColor(on);
    try {
      localStorage.setItem(STORAGE_KEY, on ? '1' : '0');
    } catch (_) {}
    if (!fromStorageSync) {
      try {
        if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
          chrome.storage.local.set({ hakimiEnabled: on });
        }
      } catch (_) {}
    }
    const btn = document.getElementById('hakimi-theme-toggle');
    if (btn) {
      btn.textContent = on ? '✦ 星轨皮肤' : '✧ 原版';
      btn.title = on ? '当前：紫色猫猫星轨皮肤（点击切换原版）' : '当前：原版 Gemini（点击开启星轨皮肤）';
    }
    if (on) {
      lastStarKey = '';
      scheduleScan();
    }
    syncSvgSmilAnimations();
  }

  function mount() {
    if (!document.body || document.getElementById('hakimi-theme-stage')) return;

    stageEl = document.createElement('div');
    stageEl.id = 'hakimi-theme-stage';
    stageEl.setAttribute('aria-hidden', 'true');
    stageEl.innerHTML =
      `<img class="hk-bg-img" src="${assetUrl('backdrop')}" alt=""/>` +
      '<canvas class="hk-stars-canvas"></canvas>' +
      (SVG.BG_SVG || '') +
      '<div class="hk-meteor"></div>' +
      '<div class="hk-props-layer">' +
      `  <img class="hk-prop hk-ribbon" src="${assetUrl('ribbon')}" alt=""/>` +
      `  <div class="hk-pendant-wrap"><div class="hk-pendant-cord"></div><img class="hk-pendant" src="${assetUrl('pendant')}" alt=""/></div>` +
      '  <div class="hk-hourglass-unit">' +
      '    <div class="hk-hg-thread"></div>' +
      (SVG.HG_ANCHOR_SVG || '') +
      '    <div class="hk-hg-glow"></div>' +
      (SVG.HG_RING_SVG || '') +
      `    <img class="hk-hourglass" src="${assetUrl('hourglass')}" alt=""/>` +
      '  </div>' +
      '  <div class="hk-bl-group">' +
      `    <img class="hk-cat" src="${assetUrl('cat')}" alt=""/>` +
      `    <div class="hk-lantern-wrap"><div class="hk-lantern-glow"></div><img class="hk-lantern" src="${assetUrl('lantern')}" alt=""/></div>` +
      '  </div>' +
      '  <div class="hk-hero-unit">' +
      (SVG.HERO_BACK_SVG || '') +
      '    <div class="hk-hero hk-hero-rig">' +
      `      <div class="hk-hero-layer hk-hero-back-l"><img src="${assetUrl('hero_back_l')}" alt=""/></div>` +
      `      <div class="hk-hero-layer hk-hero-back-r"><img src="${assetUrl('hero_back_r')}" alt=""/></div>` +
      `      <div class="hk-hero-layer hk-hero-body"><img src="${assetUrl('hero_body')}" alt=""/></div>` +
      '      <div class="hk-hero-layer hk-hero-head-group">' +
      `        <div class="hk-hero-layer hk-hero-ear-l"><img src="${assetUrl('hero_ear_l')}" alt=""/></div>` +
      `        <div class="hk-hero-layer hk-hero-ear-r"><img src="${assetUrl('hero_ear_r')}" alt=""/></div>` +
      `        <div class="hk-hero-layer hk-hero-ahoge"><img src="${assetUrl('hero_ahoge')}" alt=""/></div>` +
      `        <div class="hk-hero-layer hk-hero-front-lock"><img src="${assetUrl('hero_front_lock')}" alt=""/></div>` +
      `        <div class="hk-hero-layer hk-hero-head"><img src="${assetUrl('hero_head')}" alt=""/></div>` +
      '      </div>' +
      '    </div>' +
      (SVG.HERO_FRONT_SVG || '') +
      '  </div>' +
      '</div>' +
      (SVG.BOKEH_HTML || '') +
      '<div class="hk-reading-veil"></div>' +
      (SVG.FRAME_SVG || '');

    document.body.prepend(stageEl);
    starsCanvasEl = stageEl.querySelector('.hk-stars-canvas');

    const btn = document.createElement('button');
    btn.id = 'hakimi-theme-toggle';
    btn.type = 'button';
    btn.addEventListener('click', () => {
      setEnabled(!document.documentElement.classList.contains('hakimi-theme-on'));
    });

    const pBtn = document.createElement('button');
    pBtn.id = 'hakimi-perf-toggle';
    pBtn.type = 'button';
    pBtn.addEventListener('click', () => {
      setPerfMode(!document.documentElement.classList.contains('hakimi-perf-mode'));
    });

    document.body.append(pBtn, btn);

    setEnabled(readSavedEnabled(), true);
    setPerfMode(readSavedPerfMode(), true);
    syncFullscreenControlsVisibility();
    syncWindowIdleState();
    document.addEventListener('visibilitychange', syncWindowIdleState);
    document.addEventListener('fullscreenchange', syncFullscreenControlsVisibility);
    document.addEventListener('webkitfullscreenchange', syncFullscreenControlsVisibility);
    window.addEventListener('blur', syncWindowIdleState);
    window.addEventListener('focus', syncWindowIdleState);

    let earPerkTimer = 0;
    const triggerHakimiEarPerk = () => {
      if (!stageEl || !document.documentElement.classList.contains('hakimi-theme-on')) return;
      if (document.documentElement.classList.contains('hakimi-perf-mode') || document.documentElement.classList.contains('hakimi-window-idle')) return;
      const rig = stageEl.querySelector('.hk-hero-rig');
      if (!rig) return;
      rig.classList.remove('hk-hero-alert');
      void rig.offsetWidth;
      rig.classList.add('hk-hero-alert');
      if (earPerkTimer) clearTimeout(earPerkTimer);
      earPerkTimer = setTimeout(() => {
        rig.classList.remove('hk-hero-alert');
        earPerkTimer = 0;
      }, 900);
    };
    document.addEventListener('keydown', (ev) => {
      if (ev && ev.key === 'Escape') {
        requestAnimationFrame(syncFullscreenControlsVisibility);
        setTimeout(syncFullscreenControlsVisibility, 180);
      }
      if (ev && ev.key === 'Enter' && !ev.shiftKey && ev.target && ev.target.closest && ev.target.closest('.ql-editor, textarea, [contenteditable="true"], [data-hk-surface="composer"]')) {
        triggerHakimiEarPerk();
      }
    }, true);
    document.addEventListener('click', (ev) => {
      const btnEl = ev && ev.target && ev.target.closest && ev.target.closest('button[aria-label*="发送"], button[aria-label*="Send" i], button.send-button');
      if (btnEl) triggerHakimiEarPerk();
    }, true);
    if (document.documentElement.classList.contains('hakimi-theme-on')) {
      scanAndTagSurfaces();
    }

    // Sync with extension popup & across tabs
    try {
      if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
        chrome.storage.local.get(['hakimiEnabled', 'hakimiPerfMode'], (res) => {
          if (typeof res.hakimiEnabled === 'boolean') {
            setEnabled(res.hakimiEnabled, true);
          }
          if (typeof res.hakimiPerfMode === 'boolean') {
            setPerfMode(res.hakimiPerfMode, true);
          }
        });
        chrome.storage.onChanged.addListener((changes, area) => {
          if (area === 'local' && changes.hakimiEnabled) {
            setEnabled(Boolean(changes.hakimiEnabled.newValue), true);
          }
          if (area === 'local' && changes.hakimiPerfMode) {
            setPerfMode(Boolean(changes.hakimiPerfMode.newValue), true);
          }
        });
      }
    } catch (_) {}

    const isOwnNode = (n) => Boolean(n && n.nodeType === 1 && (OWN_IDS.has(n.id) || (stageEl && stageEl.contains(n))));
    let lastImmediateScanTs = 0;
    let lastRouteChangeTs = 0;
    let lastOverlayTagTs = 0;
    let prePaintRaf = 0;
    let lastPathname = location.pathname;
    const runPrePaintScan = (force) => {
      const now = performance.now();
      const inRouteWindow = (now - lastRouteChangeTs) < 1200;
      if (!force && !inRouteWindow && now - lastImmediateScanTs < 32) {
        if (!prePaintRaf) {
          prePaintRaf = requestAnimationFrame(() => {
            prePaintRaf = 0;
            lastImmediateScanTs = performance.now();
            scanAndTagSurfaces();
          });
        }
        return;
      }
      lastImmediateScanTs = now;
      scanAndTagSurfaces();
      scheduleScan();
    };
    const runPrePaintOverlayTag = () => {
      const now = performance.now();
      if (now - lastOverlayTagTs < 16) return;
      lastOverlayTagTs = now;
      tagOverlayPopups();
    };
    const isOverlayMutation = (n) => Boolean(n && n.nodeType === 1 && n.closest && n.closest('.cdk-overlay-container'));
    const isStreamingProseMutation = (n) => Boolean(n && n.nodeType === 1 && n.closest && n.closest('model-response, message-content, user-query, .response-container, code-block'));
    const isTransientUiMutation = (n) => {
      if (!n || n.nodeType !== 1) return false;
      // Ignore hover menus/ripples/tooltips inside the sidebar or CDK overlays so hovering sidebar rows NEVER triggers rescans or card flicker
      if (n.closest && n.closest('bard-sidenav, mat-sidenav, [data-hk-surface="sidebar"], .cdk-overlay-container, .mat-ripple, .mat-mdc-button-ripple')) {
        return true;
      }
      return false;
    };
    const mo = new MutationObserver((records) => {
      let needMainScan = false;
      let needImmediatePrePaint = false;
      let needOverlayTag = false;
      let needFullscreenSync = false;
      const routeChanged = location.pathname !== lastPathname;
      if (routeChanged) {
        lastPathname = location.pathname;
        lastRouteChangeTs = performance.now();
        needImmediatePrePaint = true;
        needFullscreenSync = true;
      }
      for (let i = 0; i < records.length; i++) {
        const rec = records[i];
        if (rec.type !== 'childList' || isOwnNode(rec.target)) continue;
        for (let j = 0; j < rec.removedNodes.length; j++) {
          const r = rec.removedNodes[j];
          if (r.nodeType === 1 && !isOwnNode(r)) {
            needFullscreenSync = true;
            break;
          }
        }
        if (isOverlayMutation(rec.target)) {
          for (let j = 0; j < rec.addedNodes.length; j++) {
            const a = rec.addedNodes[j];
            if (a.nodeType === 1 && !(a.classList && (a.classList.contains('mat-ripple-element') || a.classList.contains('mat-mdc-button-ripple')))) {
              needOverlayTag = true;
              needFullscreenSync = true;
              break;
            }
          }
          continue;
        }
        if (isTransientUiMutation(rec.target)) continue;
        const inStreamingProse = isStreamingProseMutation(rec.target);
        // Only rescan when actual element nodes are added in main content (e.g. route/view switch or async settings cards)
        for (let j = 0; j < rec.addedNodes.length; j++) {
          const a = rec.addedNodes[j];
          if (a.nodeType === 1 && !isOwnNode(a)) {
            if (a.classList && (a.classList.contains('cdk-overlay-container') || a.classList.contains('cdk-overlay-pane'))) {
              needOverlayTag = true;
              needFullscreenSync = true;
            } else if (!isTransientUiMutation(a)) {
              needMainScan = true;
              needFullscreenSync = true;
              if (!inStreamingProse) needImmediatePrePaint = true;
              break;
            }
          }
        }
      }
      if (needFullscreenSync) {
        syncFullscreenControlsVisibility();
        requestAnimationFrame(syncFullscreenControlsVisibility);
      }
      // Execute BEFORE browser paint (MutationObserver microtask) so newly routed pages/cards/menus have ZERO black flash!
      if (needOverlayTag) runPrePaintOverlayTag();
      if (needImmediatePrePaint) runPrePaintScan(routeChanged);
      else if (needMainScan) scheduleScan();
    });
    mo.observe(document.body, {
      childList: true,
      subtree: true,
    });

    window.addEventListener('popstate', () => {
      syncFullscreenControlsVisibility();
      runPrePaintScan(true);
    }, { passive: true });

    document.addEventListener('click', (ev) => {
      if (ev.target && isOwnNode(ev.target)) return;
      // Only track geometry if clicking sidebar toggle/panel controls, and schedule one clean scan after SPA navigation
      if (ev.target && ev.target.closest && ev.target.closest('button, a, [role="button"], [role="tab"]')) {
        requestAnimationFrame(syncFullscreenControlsVisibility);
        setTimeout(syncFullscreenControlsVisibility, 180);
        startGeometryTrack(380);
        scheduleScan();
      }
    }, { passive: true, capture: true });

    window.addEventListener('resize', () => {
      syncFullscreenControlsVisibility();
      syncStageGeometry(false);
      startGeometryTrack(260);
      scheduleScan();
    }, { passive: true });
  }

  if (document.body) {
    mount();
  } else {
    const bodyMo = new MutationObserver(() => {
      if (document.body) {
        bodyMo.disconnect();
        mount();
      }
    });
    if (document.documentElement) {
      bodyMo.observe(document.documentElement, { childList: true });
    }
    document.addEventListener('DOMContentLoaded', () => {
      bodyMo.disconnect();
      mount();
    }, { once: true });
  }
})();
