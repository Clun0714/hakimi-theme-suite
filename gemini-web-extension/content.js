(() => {
  if (window !== window.top) return;

  const STORAGE_KEY = 'hakimi_gemini_star_theme_v1';
  const PERF_STORAGE_KEY = 'hakimi_gemini_perf_mode_v1';
  const CLARITY_STORAGE_KEY = 'hakimi_gemini_clarity_v1';
  const CLARITY_STEPS = [0.75, 1, 1.25];
  const CLARITY_LABELS = { 0.75: '清透', 1: '均衡', 1.25: '护眼' };
  const MAX_FROSTED_PROSE_CARDS = 8;
  const SVG = window.__HAKIMI_GEMINI_SVG__ || {};
  const OWN_IDS = new Set(['hakimi-theme-stage', 'hakimi-theme-toggle', 'hakimi-perf-toggle', 'hakimi-clarity-toggle']);
  const SKIP_ROLES = new Set(['dialog', 'alertdialog', 'menu', 'menubar', 'listbox', 'tooltip', 'combobox']);

  let stageEl = null;
  let starsCanvasEl = null;
  let lastStarKey = '';
  let layoutRO = null;
  let roTargets = new Set();
  let scanTimer = null;
  let geoTrackToken = 0;
  let currentClarity = 1;
  let clarityNoticeTimer = 0;
  let proseFrostRaf = 0;
  let scrollSurfaceScanTimer = 0;
  let resizeDefrostTimer = 0;
  let fullscreenRecheckTimer = 0;
  let overlayRecheckTimer = 0;
  let nativeBodyHadLight = false;
  let nativeBodyHadDark = false;
  let capturedNativeBody = false;

  const lastStageLayout = { left: -1, top: -1, width: -1, height: -1, rightOpenP: -1 };

  function normalizeClarity(val) {
    const n = Number(val);
    if (!Number.isFinite(n)) return 1;
    let best = CLARITY_STEPS[1];
    let bestDiff = Infinity;
    for (let i = 0; i < CLARITY_STEPS.length; i++) {
      const diff = Math.abs(CLARITY_STEPS[i] - n);
      if (diff < bestDiff) {
        bestDiff = diff;
        best = CLARITY_STEPS[i];
      }
    }
    return best;
  }

  function readSavedClarity() {
    try {
      const raw = localStorage.getItem(CLARITY_STORAGE_KEY);
      return raw === null ? 1 : normalizeClarity(raw);
    } catch (_) {
      return 1;
    }
  }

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

  // Pre-paint anti-flash: activate dark velvet, perf mode & clarity immediately at document_start
  currentClarity = readSavedClarity();
  if (document.documentElement) {
    document.documentElement.style.setProperty('--hk-bg-clarity', String(currentClarity));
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

  function parseGeminiUserBlueBg(bgStr) {
    if (!bgStr || bgStr === 'transparent' || bgStr === 'rgba(0, 0, 0, 0)') return false;
    const m = bgStr.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
    if (!m) return false;
    const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
    if (a <= 0.72) return false;
    return r >= 14 && r <= 86 && g >= 34 && g <= 122 && b >= 72 && b <= 192 && (b - r) >= 18;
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

  function detectPanelControlsState() {
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      return { hideControls: true, fullscreenPane: true };
    }
    if (!document.body) {
      return { hideControls: false, fullscreenPane: false };
    }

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
    let hideControls = false;
    let fullscreenPane = false;

    const isOnScreenPanelRect = (r) => Boolean(r && r.left < vw - 40 && r.right > 40 && r.top < vh - 40 && r.bottom > 40);

    // Compute widest visible main composer rect once (reused by Signal 1, 1b, 1c, 1d, and 3)
    let mainComposerRect = null;
    const composers = document.querySelectorAll('rich-textarea, [contenteditable="true"][role="textbox"], [data-hk-surface="composer"]');
    for (const cp of composers) {
      const r = isVisibleRect(cp);
      if (r && r.width >= 120 && r.height >= 20) {
        if (!mainComposerRect || r.width > mainComposerRect.width) {
          mainComposerRect = r;
        }
      }
    }

    // Signal 1: Right-side split OR fullscreen Immersive / Deep Research / Canvas / Document / Artifact Panel
    const immSel = 'immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel, response-canvas, [data-test-id*="immersive"], [data-test-id*="canvas-panel"], [class*="immersive-panel" i], [data-test-id*="doc-viewer" i], [data-test-id*="file-preview" i], [data-test-id*="drive-preview" i], [class*="doc-viewer" i], [class*="document-viewer" i], [class*="file-preview" i], [data-hk-surface="pane"]';
    const immNodes = document.querySelectorAll(immSel);
    for (const el of immNodes) {
      const r = isVisibleRect(el);
      if (!isOnScreenPanelRect(r)) continue;
      const isFullscreenPanel = r.height >= vh * 0.55 && (r.width >= availW * 0.85 || (!mainComposerRect && r.width >= Math.max(vw * 0.58, availW * 0.68)));
      const isRightSplitPanel = r.width >= 260 && r.height >= vh * 0.45 && r.top <= 96 && r.right >= vw - 160 && r.right <= vw + 80;
      if (isFullscreenPanel) {
        return { hideControls: true, fullscreenPane: true };
      }
      if (isRightSplitPanel) {
        hideControls = true;
      }
    }

    // Signal 1b: Large embedded document / Drive / Docs / Sheets / Slides iframe
    const iframes = document.querySelectorAll('iframe');
    for (const el of iframes) {
      if (OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el))) continue;
      if (/(ogs|accounts)\.google\.com/i.test(el.getAttribute('src') || '')) continue;
      const r = isVisibleRect(el);
      if (!isOnScreenPanelRect(r)) continue;
      if (
        r.width >= Math.max(360, availW * 0.45) &&
        r.height >= vh * 0.45 &&
        (r.width >= availW * 0.58 || (r.top <= 84 && r.right >= vw - 180 && r.right <= vw + 80))
      ) {
        hideControls = true;
        if (r.height >= vh * 0.55 && (r.width >= availW * 0.85 || (!mainComposerRect && r.width >= availW * 0.58))) {
          fullscreenPane = true;
        }
        return { hideControls, fullscreenPane };
      }
    }

    if (hideControls) {
      return { hideControls: true, fullscreenPane: false };
    }

    const isSettingsLikeRoute = /\/(settings|saved-info|extensions|apps|scheduled|updates|public-links|usage|gem|personal)/i.test(location.pathname || '');

    // Signal 1c: Tag-agnostic split-layout geometry (left-shifted composer + tall right-side panel)
    if (mainComposerRect && availW >= 680) {
      const stageCenterX = sidebarRight + availW * 0.5;
      const compCenterX = (mainComposerRect.left + mainComposerRect.right) * 0.5;
      if (mainComposerRect.right <= vw - 260 && (stageCenterX - compCenterX) >= Math.max(110, availW * 0.12)) {
        const splitCands = document.querySelectorAll('div, section, aside, article, [data-hk-surface="ai-prose"], [data-hk-surface="pane"]');
        for (const el of splitCands) {
          if (OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el))) continue;
          const tag = el.tagName;
          if (tag === 'CHAT-APP' || tag === 'MAT-SIDENAV-CONTENT' || tag === 'BARD-SIDENAV-CONTAINER') continue;
          if (isInsideOverlay(el)) continue;
          const r = isVisibleRect(el);
          if (!isOnScreenPanelRect(r)) continue;
          if (
            r.left >= mainComposerRect.right - 36 &&
            r.right >= vw - 120 &&
            r.right <= vw + 80 &&
            r.top <= 120 &&
            r.height >= vh * 0.48 &&
            r.width >= 260
          ) {
            return { hideControls: true, fullscreenPane: false };
          }
        }
      }
    }

    // Signal 1d: Tag-agnostic top-right panel header close/fullscreen action buttons (require >= 2 buttons so lone toggle never triggers)
    if (!isSettingsLikeRoute) {
      let topHdrCount = 0;
      let hasCloseOrFs = false;
      const hdrBtns = document.body.querySelectorAll('button, a, [role="button"]');
      for (const b of hdrBtns) {
        if (OWN_IDS.has(b.id) || (stageEl && stageEl.contains(b))) continue;
        if (isInsideOverlay(b)) continue;
        const r = isVisibleRect(b);
        if (!r) continue;
        if (r.top <= 112 && r.right >= vw - 320 && r.left < vw - 12 && r.width >= 18 && r.width <= 180 && r.height >= 18 && r.height <= 56) {
          topHdrCount++;
          const matIcon = b.querySelector('mat-icon');
          const iconText = matIcon ? `${matIcon.getAttribute('fonticon') || ''} ${matIcon.textContent || ''}` : '';
          const label = `${b.getAttribute('aria-label') || ''} ${b.getAttribute('title') || ''} ${b.getAttribute('data-test-id') || ''} ${b.textContent || ''} ${iconText}`;
          const isToggleLabel = /打开|open(?!_in_full)|展开侧边|收起侧边|toggle/i.test(label);
          if (r.right >= vw - 260 && !isToggleLabel && /关闭|close|退出全屏|exit full|全屏|fullscreen|open_in_full|close_fullscreen/i.test(label)) {
            hasCloseOrFs = true;
          }
        }
      }
      if (hasCloseOrFs && topHdrCount >= 2) {
        return { hideControls: true, fullscreenPane: !mainComposerRect };
      }
    }

    // Signal 2: Fullscreen / Expanded Card, Dialog, or Lightbox Overlay
    const dlgSel = '[role="dialog"], [role="alertdialog"], [aria-modal="true"], mat-dialog-container, .mat-mdc-dialog-container, .cdk-overlay-pane';
    const dlgNodes = document.querySelectorAll(dlgSel);
    for (const el of dlgNodes) {
      const r = isVisibleRect(el);
      if (r && r.width >= vw * 0.52 && r.height >= vh * 0.52) {
        return { hideControls: true, fullscreenPane: false };
      }
    }

    // Signal 3: Tag-agnostic fallback when no main composer is visible (skip Settings/Gem routes)
    if (isSettingsLikeRoute) {
      return { hideControls: false, fullscreenPane: false };
    }
    if (!mainComposerRect) {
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
            if (/导出|export|退出全屏|exit full|关闭|close|分享|共享|share|代码|预览|preview|编辑|edit|打印|print/i.test(label)) {
              hasDocToolbarAction = true;
              break;
            }
          }
        }
        if (hasDocToolbarAction || topBtnCount >= 3) {
          return { hideControls: true, fullscreenPane: false };
        }
      }
    }
    return { hideControls: false, fullscreenPane: false };
  }

  function isFullscreenDocumentOrCardActive() {
    return detectPanelControlsState().hideControls;
  }

  function syncFullscreenControlsVisibility() {
    if (!document.documentElement) return false;
    const state = detectPanelControlsState();
    document.documentElement.classList.toggle('hakimi-hide-top-controls', state.hideControls);
    document.documentElement.classList.toggle('hakimi-fullscreen-pane', state.fullscreenPane);
    return state.hideControls;
  }

  function scheduleFullscreenControlsRecheck(delayMs = 420) {
    if (fullscreenRecheckTimer) clearTimeout(fullscreenRecheckTimer);
    fullscreenRecheckTimer = setTimeout(() => {
      fullscreenRecheckTimer = 0;
      tagRightSplitPane();
      syncFullscreenControlsVisibility();
    }, delayMs);
  }

  function computeRightOpenProgress(vw, rightPaneLeft) {
    if (rightPaneLeft >= vw - 1) return 0;
    const openW = Math.max(0, vw - rightPaneLeft);
    const refW = Math.min(460, Math.max(260, vw * 0.22));
    return Math.round(Math.min(1, openW / refW) * 1000) / 1000;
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
    const paneCands = document.querySelectorAll('immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel, [data-test-id*="immersive"]');
    for (const el of paneCands) {
      const r = el.getBoundingClientRect();
      if (r.width >= 200 && r.height >= vh * 0.45) {
        if (r.left > sidebarRight + 180 && r.left < vw - 100) {
          rightPaneLeft = Math.min(rightPaneLeft, Math.round(r.left));
        }
        observed.push(el);
      }
    }
    const iframeCands = document.querySelectorAll('iframe');
    for (const el of iframeCands) {
      if (OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el))) continue;
      if (/(ogs|accounts)\.google\.com/i.test(el.getAttribute('src') || '')) continue;
      const r = el.getBoundingClientRect();
      if (r.width >= 300 && r.height >= vh * 0.4) {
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
      rightOpenP: computeRightOpenProgress(vw, rightPaneLeft),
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
      b.height !== lastStageLayout.height ||
      b.rightOpenP !== lastStageLayout.rightOpenP
    );
    if (changed) {
      stageEl.style.left = b.left + 'px';
      stageEl.style.top = b.top + 'px';
      stageEl.style.width = b.width + 'px';
      stageEl.style.height = b.height + 'px';
      stageEl.style.setProperty('--hk-right-open-p', String(b.rightOpenP));
      stageEl.setAttribute('data-hk-right-open', b.rightOpenP > 0 ? '1' : '0');
      lastStageLayout.left = b.left;
      lastStageLayout.top = b.top;
      lastStageLayout.width = b.width;
      lastStageLayout.height = b.height;
      lastStageLayout.rightOpenP = b.rightOpenP;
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

  function tagRightSplitPane() {
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl || !document.body) return;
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
    if (availW < 680) return;

    let mainComposerRect = null;
    const composers = document.querySelectorAll('rich-textarea, [contenteditable="true"][role="textbox"], [data-hk-surface="composer"]');
    for (const cp of composers) {
      const r = isVisibleRect(cp);
      if (r && r.width >= 120 && r.height >= 20) {
        if (!mainComposerRect || r.width > mainComposerRect.width) {
          mainComposerRect = r;
        }
      }
    }
    if (!mainComposerRect) return;
    const stageCenterX = sidebarRight + availW * 0.5;
    const compCenterX = (mainComposerRect.left + mainComposerRect.right) * 0.5;
    if (mainComposerRect.right > vw - 260 || (stageCenterX - compCenterX) < Math.max(110, availW * 0.12)) {
      return;
    }

    const minPaneW = 260;
    const matched = [];
    const cands = document.body.querySelectorAll('div, section, aside, article');
    for (let i = 0; i < cands.length; i++) {
      const el = cands[i];
      if (OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (isInsideOverlay(el)) continue;
      if (el.closest('[data-hk-surface="pane"], immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel')) {
        continue;
      }
      const r = isVisibleRect(el);
      if (!r || r.left >= vw - 40 || r.right <= 40 || r.top >= vh - 40 || r.bottom <= 40) continue;
      if (
        r.left < mainComposerRect.right - 36 ||
        r.right < vw - 120 ||
        r.right > vw + 80 ||
        r.top > 120 ||
        r.height < vh * 0.48 ||
        r.width < minPaneW
      ) {
        continue;
      }
      const st = getComputedStyle(el);
      if (!parseOpaqueNeutralBg(st.backgroundColor)) continue;
      if (matched.some((outer) => outer.contains(el))) continue;
      matched.push(el);
    }

    for (let i = 0; i < matched.length; i++) {
      const pane = matched[i];
      if (pane.getAttribute('data-hk-surface') === 'ai-prose') {
        clearAiProseAttrs(pane);
      }
      if (pane.hasAttribute('data-hk-card-pad')) {
        pane.removeAttribute('data-hk-card-pad');
      }
      if (pane.getAttribute('data-hk-surface') !== 'pane') {
        pane.setAttribute('data-hk-surface', 'pane');
      }
      const pst = getComputedStyle(pane);
      const rad = Math.max(
        parseFloat(pst.borderTopLeftRadius) || 0,
        parseFloat(pst.borderTopRightRadius) || 0,
        parseFloat(pst.borderBottomLeftRadius) || 0,
        parseFloat(pst.borderBottomRightRadius) || 0,
        parseFloat(pst.borderRadius) || 0
      );
      if (rad >= 8) {
        if (pane.getAttribute('data-hk-pane-rounded') !== '1') {
          pane.setAttribute('data-hk-pane-rounded', '1');
        }
      } else if (pane.hasAttribute('data-hk-pane-rounded')) {
        pane.removeAttribute('data-hk-pane-rounded');
      }

      pane.querySelectorAll('[data-hk-surface="ai-prose"], [data-hk-surface="card"], [data-hk-surface="inline-card"]').forEach((nested) => {
        if (nested.getAttribute('data-hk-surface') === 'ai-prose') {
          clearAiProseAttrs(nested);
        } else {
          nested.removeAttribute('data-hk-surface');
          nested.removeAttribute('data-hk-card-pad');
        }
      });
    }

    // Harmonize ALL visible side panes deterministically (including late-streaming Deep Research sub-boxes)
    const allPanes = document.body.querySelectorAll('[data-hk-surface="pane"], immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel');
    for (let i = 0; i < allPanes.length; i++) {
      const pane = allPanes[i];
      if (OWN_IDS.has(pane.id) || stageEl.contains(pane)) continue;
      const pr = isVisibleRect(pane);
      if (!pr) continue;

      // Style clickable rounded activity list rows inside right-hand side panels (e.g. Agent "活动记录")
      const rowCands = pane.querySelectorAll('button, a, li, mat-list-item, [role="button"], [role="listitem"], [tabindex="0"], div');
      for (let j = 0; j < rowCands.length; j++) {
        const k = rowCands[j];
        if (OWN_IDS.has(k.id)) continue;
        if (k.closest('code-block, .code-block, table, [data-hk-surface="pane-row"], [data-hk-surface="pane-pill"]')) continue;
        const kr = isVisibleRect(k);
        if (!kr) continue;
        if (kr.top <= pr.top + 64 || kr.width < Math.max(180, pr.width * 0.62) || kr.height < 42 || kr.height > 160) continue;
        if (!k.textContent || k.textContent.trim().length < 3) continue;
        const kst = getComputedStyle(k);
        if (kst.display === 'inline') continue;
        if (!parseOpaqueNeutralBg(kst.backgroundColor)) continue;
        const kRad = Math.max(
          parseFloat(kst.borderTopLeftRadius) || 0,
          parseFloat(kst.borderTopRightRadius) || 0,
          parseFloat(kst.borderBottomLeftRadius) || 0,
          parseFloat(kst.borderBottomRightRadius) || 0,
          parseFloat(kst.borderRadius) || 0
        );
        if (kRad < 8) continue;
        const isRowEl = (
          k.tagName === 'BUTTON' ||
          k.tagName === 'A' ||
          k.tagName === 'LI' ||
          k.tagName === 'MAT-LIST-ITEM' ||
          k.getAttribute('role') === 'button' ||
          k.getAttribute('role') === 'listitem' ||
          k.getAttribute('tabindex') === '0' ||
          kst.cursor === 'pointer' ||
          Boolean(k.querySelector('svg, mat-icon'))
        );
        if (!isRowEl || k.querySelector('[data-hk-surface="pane-row"]')) continue;
        k.setAttribute('data-hk-surface', 'pane-row');
        const innerWraps = k.querySelectorAll('div, span, section, a, button, mat-list-item, [role="button"]');
        for (let m = 0; m < innerWraps.length; m++) {
          const iw = innerWraps[m];
          if (iw.hasAttribute('data-hk-surface')) continue;
          const ir = iw.getBoundingClientRect();
          if (ir.width < kr.width * 0.72 || ir.height < kr.height * 0.65) continue;
          if (parseOpaqueNeutralBg(getComputedStyle(iw).backgroundColor)) {
            iw.setAttribute('data-hk-surface', 'pane-row-clear');
          }
        }
      }

      const inner = pane.querySelectorAll('div, section, article');
      for (let j = 0; j < inner.length; j++) {
        const k = inner[j];
        if (OWN_IDS.has(k.id)) continue;
        const kSurf = k.getAttribute('data-hk-surface');
        if (kSurf === 'pane-clear' || kSurf === 'pane-subcard' || kSurf === 'pane-row' || kSurf === 'pane-row-clear' || kSurf === 'pane-pill') continue;
        if (k.closest('[data-hk-surface="pane-row"]')) continue;
        if (k.closest('code-block, .code-block, table, button, a, [role="button"]')) continue;
        const kr = k.getBoundingClientRect();
        if (kr.width < 200 || kr.height < 36) continue;
        const kst = getComputedStyle(k);
        if (!parseOpaqueNeutralBg(kst.backgroundColor)) continue;
        const kRad = Math.max(
          parseFloat(kst.borderTopLeftRadius) || 0,
          parseFloat(kst.borderTopRightRadius) || 0,
          parseFloat(kst.borderBottomLeftRadius) || 0,
          parseFloat(kst.borderBottomRightRadius) || 0,
          parseFloat(kst.borderRadius) || 0
        );
        const hasVisibleBorder = parseFloat(kst.borderTopWidth) > 0 && kst.borderTopColor !== 'rgba(0, 0, 0, 0)' && kst.borderTopColor !== 'transparent';
        if (kr.width >= pr.width * 0.92 && kr.height >= pr.height * 0.85 && kRad <= 6 && !hasVisibleBorder) {
          k.setAttribute('data-hk-surface', 'pane-clear');
        } else if (kRad >= 8) {
          k.setAttribute('data-hk-surface', 'pane-subcard');
        }
      }

      // Uniformly style all rounded pill buttons in the panel's top header strip (目录 / 复制 / 文档 / 创建)
      const hdrPills = pane.querySelectorAll('button, a, [role="button"]');
      for (let j = 0; j < hdrPills.length; j++) {
        const b = hdrPills[j];
        if (OWN_IDS.has(b.id) || b.getAttribute('data-hk-surface') === 'pane-pill') continue;
        const br = isVisibleRect(b);
        if (!br) continue;
        if (br.top < pr.top - 4 || br.top > pr.top + 88 || br.width < 40 || br.width > 220 || br.height < 24 || br.height > 54) continue;
        if (br.width <= 44 && Math.abs(br.width - br.height) <= 4) continue;
        const bst = getComputedStyle(b);
        const bRad = Math.max(
          parseFloat(bst.borderTopLeftRadius) || 0,
          parseFloat(bst.borderTopRightRadius) || 0,
          parseFloat(bst.borderBottomLeftRadius) || 0,
          parseFloat(bst.borderBottomRightRadius) || 0,
          parseFloat(bst.borderRadius) || 0
        );
        if (bRad < 10) continue;
        let hasPillBg = parseOpaqueNeutralBg(bst.backgroundColor) || b.getAttribute('data-hk-surface') === 'top-pill';
        if (!hasPillBg) {
          const innerBgEl = b.querySelector('span, div');
          if (innerBgEl && parseOpaqueNeutralBg(getComputedStyle(innerBgEl).backgroundColor)) {
            hasPillBg = true;
          }
        }
        if (hasPillBg) {
          b.setAttribute('data-hk-surface', 'pane-pill');
        }
      }
    }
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

    tagRightSplitPane();

    const isSettingsLikePage = /\/(settings|saved-info|extensions|apps|scheduled|updates|public-links|usage|gems|personal|mystuff|library)/i.test(location.pathname || '');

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

      const isFullMainWidthStage = (rect.right >= vw - 24 && rect.width >= vw * 0.52 && rad <= 6 && rect.height >= 120);
      if (
        !isSpan &&
        isOpaqueBg &&
        rad <= 6 &&
        !el.closest('immersive-panel, code-immersive-panel, extended-response-panel, [data-hk-surface="pane"], model-response, user-query, [data-hk-surface="ai-prose"], [data-hk-surface="bubble"]') &&
        (
          (rect.height >= vh * 0.48 && rect.width >= 320 && (rect.left >= 40 || rect.width >= vw * 0.55)) ||
          (rect.height >= vh * 0.35 && rect.width >= vw * 0.42 && rect.left >= 40) ||
          isFullMainWidthStage
        )
      ) {
        el.setAttribute('data-hk-surface', 'stage');
        continue;
      }

      // Skip elements inside left sidebar, composer, or chat message prose
      if (el.closest('[data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, [data-hk-surface="composer"], model-response, user-query, message-content, [data-hk-surface="ai-prose"], [data-hk-surface="bubble"]')) continue;

      if (!isSpan && isSettingsLikePage) {
        const isInteractive = el.tagName === 'A' || el.tagName === 'BUTTON' || el.getAttribute('role') === 'button' || el.getAttribute('tabindex') === '0' || st.cursor === 'pointer';
        const hasBorder = parseFloat(st.borderTopWidth) > 0 && st.borderTopColor !== 'rgba(0, 0, 0, 0)';
        const padX = Math.max(parseFloat(st.paddingLeft) || 0, parseFloat(st.paddingRight) || 0);

        // Settings / usage / promo / interactive preference row cards
        const isOpaqueCard = isOpaqueBg && rad >= 4 && rect.width >= 200 && rect.width <= vw * 0.88 && rect.height >= 44 && rect.height <= 420;
        const isInteractiveCard = (
          isInteractive &&
          rect.width >= 260 &&
          rect.width <= vw * 0.88 &&
          rect.height >= 52 &&
          rect.height <= 280 &&
          Boolean(el.textContent && el.textContent.trim().length >= 4)
        );
        const isSettingsItemRow = (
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
      if (b.closest('[data-hk-surface="pane"], immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel')) continue;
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
    const clarityBtn = document.getElementById('hakimi-clarity-toggle');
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
        const perfRNum = nextRNum + toggleW + 8;
        const perfR = perfRNum + 'px';
        if (perfBtn.style.height !== nextH) perfBtn.style.height = nextH;
        if (perfBtn.style.right !== perfR) perfBtn.style.right = perfR;
        if (perfBtn.style.top !== nextT) perfBtn.style.top = nextT;
        if (clarityBtn) {
          const perfW = Math.round(perfBtn.getBoundingClientRect().width) || 74;
          const clarityR = (perfRNum + perfW + 8) + 'px';
          if (clarityBtn.style.height !== nextH) clarityBtn.style.height = nextH;
          if (clarityBtn.style.right !== clarityR) clarityBtn.style.right = clarityR;
          if (clarityBtn.style.top !== nextT) clarityBtn.style.top = nextT;
        }
      }
    }

    // Harmonize expand fade masks & chevron buttons inside long user message bubbles (and short fallback user bubbles)
    const bubbles = document.body.querySelectorAll('.user-query-bubble-with-background, user-query');
    for (let i = 0; i < bubbles.length; i++) {
      const b = bubbles[i];
      if (b.tagName === 'USER-QUERY' && !b.querySelector('.user-query-bubble-with-background, [data-hk-surface="bubble"]')) {
        const bCands = b.querySelectorAll('div, span, p');
        for (let k = 0; k < bCands.length; k++) {
          const cand = bCands[k];
          if (cand.hasAttribute('data-hk-surface') || cand.closest('button, [role="button"]')) continue;
          if (cand.parentElement && cand.parentElement.closest('[data-hk-surface="bubble"]')) continue;
          const r = cand.getBoundingClientRect();
          if (r.width < 48 || r.width > 760 || r.height < 26 || r.height > 640) continue;
          const cst = getComputedStyle(cand);
          if (cst.display === 'none' || cst.visibility === 'hidden') continue;
          const rad = Math.max(
            parseFloat(cst.borderTopLeftRadius) || 0,
            parseFloat(cst.borderTopRightRadius) || 0,
            parseFloat(cst.borderBottomLeftRadius) || 0,
            parseFloat(cst.borderBottomRightRadius) || 0,
            parseFloat(cst.borderRadius) || 0
          );
          if (rad >= 14 && (parseOpaqueNeutralBg(cst.backgroundColor) || parseGeminiUserBlueBg(cst.backgroundColor))) {
            cand.setAttribute('data-hk-surface', 'bubble');
            break;
          }
        }
      }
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

    tagAiProseCards();
    syncProseFrostCap();
    tagOverlayPopups();
    syncStageGeometry(true);
  }

  function getEffectiveStageWidth(vw) {
    return lastStageLayout.width > 0 ? lastStageLayout.width : vw;
  }

  function getMaxAiCardWidth(stageW) {
    return stageW >= 920 ? Math.min(860, Math.round(stageW * 0.78)) : Math.min(860, Math.round(stageW * 0.94));
  }

  function clearAiProseAttrs(el) {
    if (!el) return;
    el.removeAttribute('data-hk-surface');
    el.removeAttribute('data-hk-frosted');
    el.removeAttribute('data-hk-prose-inset');
    el.style.removeProperty('--hk-prose-inset-l');
    el.style.removeProperty('--hk-prose-inset-r');
  }

  function applyProseInset(el, inset) {
    if (!el) return;
    if (inset && Number.isFinite(inset.insetL) && Number.isFinite(inset.insetR)) {
      const lVal = `${Math.max(0, Math.round(inset.insetL))}px`;
      const rVal = `${Math.max(0, Math.round(inset.insetR))}px`;
      if (el.getAttribute('data-hk-prose-inset') !== '1') {
        el.setAttribute('data-hk-prose-inset', '1');
      }
      if (el.style.getPropertyValue('--hk-prose-inset-l') !== lVal) {
        el.style.setProperty('--hk-prose-inset-l', lVal);
      }
      if (el.style.getPropertyValue('--hk-prose-inset-r') !== rVal) {
        el.style.setProperty('--hk-prose-inset-r', rVal);
      }
    } else {
      if (el.hasAttribute('data-hk-prose-inset')) {
        el.removeAttribute('data-hk-prose-inset');
      }
      if (el.style.getPropertyValue('--hk-prose-inset-l')) {
        el.style.removeProperty('--hk-prose-inset-l');
      }
      if (el.style.getPropertyValue('--hk-prose-inset-r')) {
        el.style.removeProperty('--hk-prose-inset-r');
      }
    }
  }

  function computeProseContentInsets(containerEl, stageW) {
    if (!containerEl || !containerEl.isConnected) return null;
    const cr = containerEl.getBoundingClientRect();
    if (cr.width < 200) return null;
    const maxElemW = Math.min(860, stageW * 0.80);
    const nonTableItems = containerEl.querySelectorAll(
      'message-content, .markdown, .markdown-main-panel, .response-container-content, .model-response-text, p, ul, ol, h1, h2, h3, h4, h5, h6, blockquote, pre, code-block, .code-block, response-element'
    );
    let minLeft = Infinity;
    let maxRight = -Infinity;
    let count = 0;
    const measureItems = (nodeList, skipTables) => {
      for (let i = 0; i < nodeList.length; i++) {
        const it = nodeList[i];
        if (!it.isConnected || OWN_IDS.has(it.id) || (stageEl && stageEl.contains(it))) continue;
        if (skipTables && it.closest && it.closest('table, table-block, .table-block, [data-hk-surface="table-wrap"], [data-hk-surface="table-footer"]')) continue;
        const r = it.getBoundingClientRect();
        if (r.width < 24 || r.height < 10 || r.width > maxElemW) continue;
        const st = getComputedStyle(it);
        if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) continue;
        if (r.left < minLeft) minLeft = r.left;
        if (r.right > maxRight) maxRight = r.right;
        count++;
      }
    };
    measureItems(nonTableItems, true);
    if (!count) {
      measureItems(containerEl.querySelectorAll('table'), false);
    }
    if (!count || !Number.isFinite(minLeft) || !Number.isFinite(maxRight)) return null;
    const contentW = maxRight - minLeft;
    if (contentW < 120 || contentW > Math.min(880, stageW * 0.82)) return null;
    const insetL = Math.max(0, Math.round(minLeft - cr.left - 22));
    const insetR = Math.max(0, Math.round(cr.right - maxRight - 22));
    const cardW = cr.width - insetL - insetR;
    if (cardW < 180 || cardW > Math.min(900, stageW * 0.84)) return null;
    if (insetL < 20 && insetR < 20) return null;
    return { insetL, insetR };
  }

  function isTableOnlyContainer(node, tbl, stopEl) {
    if (!node || node.nodeType !== 1 || node === stopEl || !stopEl.contains(node)) return false;
    if (OWN_IDS.has(node.id) || (stageEl && stageEl.contains(node))) return false;
    if (node.matches && node.matches('.markdown, .markdown-main-panel, message-content, .response-container, .response-container-content, .model-response-text, model-response')) {
      return false;
    }
    if (node.querySelectorAll('table').length !== 1) return false;
    const proseBlocks = node.querySelectorAll('p, h1, h2, h3, h4, h5, h6, ul, ol, blockquote, code-block, .code-block');
    for (let i = 0; i < proseBlocks.length; i++) {
      const el = proseBlocks[i];
      if (!tbl.contains(el) && !(el.closest && el.closest('table, [data-hk-surface="table-footer"]'))) {
        return false;
      }
    }
    return true;
  }

  function setTableMaxWidthVar(el, maxAllowedW) {
    if (!el) return;
    if (maxAllowedW !== null && Number.isFinite(maxAllowedW)) {
      const val = `${maxAllowedW}px`;
      if (el.style.getPropertyValue('--hk-table-max-w') !== val) {
        el.style.setProperty('--hk-table-max-w', val);
      }
    } else if (el.style.getPropertyValue('--hk-table-max-w')) {
      el.style.removeProperty('--hk-table-max-w');
    }
  }

  function tagProseTables() {
    if (!document.body || !stageEl) return;
    const tableSet = new Set();
    document.body.querySelectorAll('[data-hk-surface="ai-prose"] table, model-response table').forEach((t) => {
      if (OWN_IDS.has(t.id) || stageEl.contains(t)) return;
      if (t.closest('immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, [data-hk-surface="pane"], [data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, .cdk-overlay-pane')) return;
      tableSet.add(t);
    });
    tableSet.forEach((tbl) => {
      const card = tbl.closest('[data-hk-surface="ai-prose"]');
      if (!card) return;
      let maxAllowedW = null;
      if (card.getAttribute('data-hk-prose-inset') === '1') {
        const cardRect = card.getBoundingClientRect();
        const insetL = parseFloat(card.style.getPropertyValue('--hk-prose-inset-l')) || 0;
        const insetR = parseFloat(card.style.getPropertyValue('--hk-prose-inset-r')) || 0;
        maxAllowedW = Math.max(260, Math.round(cardRect.width - insetL - insetR - 44));
      }

      const chain = [];
      let cur = tbl.parentElement;
      while (cur && cur !== card && isTableOnlyContainer(cur, tbl, card)) {
        chain.push(cur);
        cur = cur.parentElement;
      }

      if (chain.length > 0) {
        const outerWrap = chain[chain.length - 1];
        if (outerWrap.getAttribute('data-hk-surface') !== 'table-wrap') {
          outerWrap.setAttribute('data-hk-surface', 'table-wrap');
        }
        setTableMaxWidthVar(outerWrap, maxAllowedW);
        setTableMaxWidthVar(tbl, null);

        if (chain.length > 1) {
          if (outerWrap.hasAttribute('data-hk-table-self-scroll')) {
            outerWrap.removeAttribute('data-hk-table-self-scroll');
          }
          const scrollWrap = chain[0];
          if (scrollWrap.getAttribute('data-hk-surface') !== 'table-scroll') {
            scrollWrap.setAttribute('data-hk-surface', 'table-scroll');
          }
          for (let i = 1; i < chain.length - 1; i++) {
            const mid = chain[i];
            if (mid.getAttribute('data-hk-surface') !== 'table-clamp') {
              mid.setAttribute('data-hk-surface', 'table-clamp');
            }
            setTableMaxWidthVar(mid, maxAllowedW);
          }
          const footerParents = new Set([outerWrap]);
          if (scrollWrap.parentElement && outerWrap.contains(scrollWrap.parentElement)) {
            footerParents.add(scrollWrap.parentElement);
          }
          footerParents.forEach((fp) => {
            for (let k = 0; k < fp.children.length; k++) {
              const sib = fp.children[k];
              if (sib === scrollWrap || sib.contains(tbl) || sib === tbl) continue;
              if (sib.querySelector && sib.querySelector('button, [role="button"]')) {
                if (sib.getAttribute('data-hk-surface') !== 'table-footer') {
                  sib.setAttribute('data-hk-surface', 'table-footer');
                }
              }
            }
          });
        } else {
          if (outerWrap.getAttribute('data-hk-table-self-scroll') !== '1') {
            outerWrap.setAttribute('data-hk-table-self-scroll', '1');
          }
        }
      } else {
        setTableMaxWidthVar(tbl, maxAllowedW);
      }
    });
  }

  function getDomDepthFrom(node, ancestor) {
    let depth = 0;
    let cur = node;
    while (cur && cur !== ancestor && depth < 64) {
      depth++;
      cur = cur.parentElement;
    }
    return depth;
  }

  function resolveAiProseTarget(respEl, stageW) {
    if (!respEl || !respEl.isConnected) return null;
    const rr = respEl.getBoundingClientRect();
    if (rr.width < 180 || rr.height < 28) return null;
    const maxCardW = getMaxAiCardWidth(stageW);
    if (rr.width <= maxCardW) {
      return { target: respEl, inset: null };
    }

    const minChildH = Math.max(28, rr.height * 0.40);
    const knownCands = respEl.querySelectorAll(
      '.presented-response-container, .response-container, .response-container-content, .model-response-text, message-content, .markdown-main-panel'
    );
    let bestChild = null;
    let bestDepth = Infinity;
    for (let i = 0; i < knownCands.length; i++) {
      const c = knownCands[i];
      if (OWN_IDS.has(c.id) || (stageEl && stageEl.contains(c))) continue;
      if (c.closest('button, code-block, .code-block, table, .cdk-overlay-pane')) continue;
      const r = c.getBoundingClientRect();
      if (r.width < 200 || r.width > maxCardW || r.height < minChildH) continue;
      const st = getComputedStyle(c);
      if (st.display === 'none' || st.visibility === 'hidden' || st.display === 'inline') continue;
      const depth = getDomDepthFrom(c, respEl);
      if (depth < bestDepth) {
        bestDepth = depth;
        bestChild = c;
      }
    }
    if (bestChild) {
      return { target: bestChild, inset: null };
    }

    const minStructH = Math.max(28, rr.height * 0.45);
    const structCands = respEl.querySelectorAll('div, section, article');
    for (let i = 0; i < structCands.length; i++) {
      const c = structCands[i];
      if (OWN_IDS.has(c.id) || (stageEl && stageEl.contains(c))) continue;
      if (c.getAttribute('role') === 'button' || c.closest('button, code-block, .code-block, table, .cdk-overlay-pane')) continue;
      const r = c.getBoundingClientRect();
      if (r.width < 200 || r.width > maxCardW || r.height < minStructH) continue;
      if (!c.querySelector('message-content, .markdown, .markdown-main-panel, p, ul, code-block')) continue;
      const st = getComputedStyle(c);
      if (st.display === 'none' || st.visibility === 'hidden' || st.display === 'inline') continue;
      const depth = getDomDepthFrom(c, respEl);
      if (depth < bestDepth) {
        bestDepth = depth;
        bestChild = c;
      }
    }
    if (bestChild) {
      return { target: bestChild, inset: null };
    }

    const inset = computeProseContentInsets(respEl, stageW);
    if (inset) {
      return { target: respEl, inset };
    }
    return null;
  }

  function tagAiProseCards() {
    if (!document.body || !stageEl) return;
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    const stageW = getEffectiveStageWidth(vw);
    const maxCardW = getMaxAiCardWidth(stageW);

    // 1. Classic Gemini Chat (<model-response>) — resolve compact centered card or inset ::before
    const responses = document.body.querySelectorAll('model-response');
    for (let i = 0; i < responses.length; i++) {
      const el = responses[i];
      if (OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (el.closest('immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, [data-hk-surface="pane"], [data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, .cdk-overlay-pane')) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width < 180 || rect.height < 28) continue;
      const hasBody = Boolean((el.textContent && el.textContent.trim().length > 0) || el.querySelector('code-block, pre, table, img, svg'));
      if (!hasBody) continue;
      if (el.parentElement && el.parentElement.closest('[data-hk-surface="ai-prose"]')) continue;

      const existingChild = el.querySelector('[data-hk-surface="ai-prose"]');
      if (el.getAttribute('data-hk-surface') !== 'ai-prose' && existingChild) {
        const cr = existingChild.getBoundingClientRect();
        if (cr.width >= 180 && cr.width <= maxCardW && cr.height >= 28 && !existingChild.hasAttribute('data-hk-prose-inset')) {
          continue;
        }
        clearAiProseAttrs(existingChild);
      }

      const resolved = resolveAiProseTarget(el, stageW);
      if (el.getAttribute('data-hk-surface') === 'ai-prose') {
        if (!resolved) {
          clearAiProseAttrs(el);
          continue;
        }
        if (resolved.target === el) {
          applyProseInset(el, resolved.inset);
          continue;
        }
        clearAiProseAttrs(el);
      }

      if (!resolved) continue;
      const { target, inset } = resolved;
      target.querySelectorAll('[data-hk-surface="ai-prose"]').forEach((nested) => {
        clearAiProseAttrs(nested);
      });
      if (target.getAttribute('data-hk-surface') !== 'ai-prose') {
        target.setAttribute('data-hk-surface', 'ai-prose');
      }
      applyProseInset(target, inset);
    }

    // 2. Gemini Agent Multi-Bubble Interface (dark AI reply bubbles & native blue user bubbles)
    const hasMainComposer = Boolean(document.querySelector('rich-textarea, [contenteditable="true"], [role="textbox"], [data-hk-surface="composer"]'));
    if (!hasMainComposer || /\/(settings|saved-info|extensions|apps|scheduled|updates|public-links|usage|gem|personal)/i.test(location.pathname || '')) {
      tagProseTables();
      return;
    }
    const feedScope = document.querySelector('chat-window, infinite-scroller, .chat-history-scroll-container, [role="feed"], main') || document.body;
    const cands = feedScope.querySelectorAll('div, article, section');
    for (let i = 0; i < cands.length; i++) {
      const el = cands[i];
      if (OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (el.hasAttribute('data-hk-surface')) continue;
      if (el.closest('[data-hk-surface="ai-prose"], [data-hk-surface="bubble"], model-response, user-query, code-block, .code-block, table, header, top-bar-actions, [data-hk-surface="top-bar-clear"], [data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, side-navigation-content, [data-hk-surface="composer"], immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, [data-hk-surface="pane"], .cdk-overlay-pane, [role="dialog"], [role="alertdialog"]')) {
        continue;
      }
      if (el.getAttribute('role') === 'button' || el.getAttribute('tabindex') === '0') continue;
      if (el.querySelector('[data-hk-surface="composer"], rich-textarea, textarea, [contenteditable="true"], [role="textbox"]')) continue;
      const rect = el.getBoundingClientRect();
      if (rect.height >= vh * 0.48 && rect.top <= 120 && rect.right >= vw - 120 && rect.width >= 260) continue;
      if (rect.width < 60 || rect.width > maxCardW || rect.height < 32 || rect.height > 2600) continue;
      if (rect.width < 220 && rect.height <= 56 && rect.top <= 56) continue;
      const hasBody = Boolean((el.textContent && el.textContent.trim().length > 0) || el.querySelector('code-block, pre, table, img'));
      if (!hasBody) continue;

      const st = getComputedStyle(el);
      if (st.display === 'inline' || st.visibility === 'hidden') continue;
      const rad = Math.max(
        parseFloat(st.borderTopLeftRadius) || 0,
        parseFloat(st.borderTopRightRadius) || 0,
        parseFloat(st.borderBottomLeftRadius) || 0,
        parseFloat(st.borderBottomRightRadius) || 0,
        parseFloat(st.borderRadius) || 0
      );
      if (rad < 12) continue;

      if (parseGeminiUserBlueBg(st.backgroundColor) && rect.width <= 720 && rect.height <= 640) {
        el.setAttribute('data-hk-surface', 'bubble');
      } else if (parseOpaqueNeutralBg(st.backgroundColor)) {
        const isRightShortUserBubble = (
          rad >= 16 &&
          rect.width >= 60 &&
          rect.width <= 520 &&
          rect.height >= 32 &&
          rect.height <= 120 &&
          rect.left >= ((lastStageLayout.left > 0 ? lastStageLayout.left : 0) + stageW * 0.48) &&
          !el.querySelector('button, [role="button"]') &&
          ((el.textContent || '').trim().length <= 120)
        );
        if (isRightShortUserBubble) {
          el.setAttribute('data-hk-surface', 'bubble');
        } else if (rect.width >= 160 && rect.height >= 36) {
          if (!isFullscreenModal(el, vw, vh) && !isInsideOverlay(el)) {
            el.setAttribute('data-hk-surface', 'ai-prose');
          }
        }
      }
    }
    tagChatEntryCards(feedScope, vw, vh, maxCardW);
    tagProseTables();
  }

  function tagChatEntryCards(feedScope, vw, vh, maxCardW) {
    if (!feedScope || !stageEl) return;
    const sel = 'div, article, section, mat-card, button, a, [role="button"], [tabindex="0"], [class*="entry-chip" i], [class*="entry-card" i], [class*="artifact" i], [class*="report-card" i], [class*="immersive-entry" i]';
    const cands = feedScope.querySelectorAll(sel);
    for (let i = 0; i < cands.length; i++) {
      const el = cands[i];
      if (OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (el.hasAttribute('data-hk-surface')) continue;
      if (el.closest('[data-hk-surface="sidebar"], bard-sidenav, mat-sidenav, side-navigation-content, [data-hk-surface="composer"], immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel, [data-hk-surface="pane"], .cdk-overlay-pane, [role="dialog"], [role="alertdialog"], user-query, [data-hk-surface="bubble"], code-block, .code-block, table, [data-hk-surface="table-wrap"], header, top-bar-actions, [data-hk-surface="top-bar-clear"], [data-hk-surface="card"], [data-hk-surface="inline-card"]')) {
        continue;
      }
      if (el.querySelector('[data-hk-surface="composer"], rich-textarea, textarea, [contenteditable="true"], [role="textbox"]')) continue;
      if (el.querySelector('[data-hk-surface="card"], [data-hk-surface="inline-card"], [data-hk-surface="ai-prose"]')) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width < 240 || rect.width > maxCardW || rect.height < 48 || rect.height > 420 || rect.top < 48) continue;
      if ((el.textContent || '').trim().length < 3) continue;
      const st = getComputedStyle(el);
      if (st.display === 'inline' || st.display === 'none' || st.visibility === 'hidden') continue;
      if (!parseOpaqueNeutralBg(st.backgroundColor)) continue;
      const rad = Math.max(
        parseFloat(st.borderTopLeftRadius) || 0,
        parseFloat(st.borderTopRightRadius) || 0,
        parseFloat(st.borderBottomLeftRadius) || 0,
        parseFloat(st.borderBottomRightRadius) || 0,
        parseFloat(st.borderRadius) || 0
      );
      if (rad < 10) continue;
      if (isFullscreenModal(el, vw, vh) || isInsideOverlay(el)) continue;

      const isInsideProse = Boolean(el.closest('[data-hk-surface="ai-prose"]'));
      el.setAttribute('data-hk-surface', isInsideProse ? 'inline-card' : 'card');

      const kids = el.querySelectorAll('div, section, article');
      for (let j = 0; j < kids.length; j++) {
        const k = kids[j];
        if (k.hasAttribute('data-hk-surface') || k.closest('button, a')) continue;
        const kr = k.getBoundingClientRect();
        if (kr.width < rect.width * 0.72 || kr.height < rect.height * 0.65) continue;
        if (parseOpaqueNeutralBg(getComputedStyle(k).backgroundColor)) {
          k.setAttribute('data-hk-surface', 'card-clear');
        }
      }
    }
  }

  function syncProseFrostCap() {
    if (!document.body) return;
    const cards = document.body.querySelectorAll('[data-hk-surface="ai-prose"]');
    if (!cards.length) return;
    const root = document.documentElement;
    const allowFrost = (
      root.classList.contains('hakimi-theme-on') &&
      !root.classList.contains('hakimi-perf-mode') &&
      root.getAttribute('data-hk-resizing') !== '1'
    );
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    const stageW = getEffectiveStageWidth(vw);
    let insetUpdated = false;
    for (let i = 0; i < cards.length; i++) {
      const card = cards[i];
      if (!card.isConnected || card.getAttribute('data-hk-prose-inset') !== '1') continue;
      const r = card.getBoundingClientRect();
      if (r.height < 24 || r.bottom < -120 || r.top > vh + 120) continue;
      const inset = computeProseContentInsets(card, stageW);
      if (inset) {
        applyProseInset(card, inset);
        insetUpdated = true;
      }
    }
    if (insetUpdated) tagProseTables();
    if (!allowFrost) {
      for (let i = 0; i < cards.length; i++) {
        cards[i].removeAttribute('data-hk-frosted');
      }
      return;
    }
    const center = vh * 0.5;
    const visible = [];
    for (let i = 0; i < cards.length; i++) {
      const card = cards[i];
      if (!card.isConnected) continue;
      const r = card.getBoundingClientRect();
      if (r.height < 24 || r.bottom < -120 || r.top > vh + 120) continue;
      const dist = (center >= r.top && center <= r.bottom)
        ? 0
        : Math.min(Math.abs(r.top - center), Math.abs(r.bottom - center));
      visible.push({ card, dist });
    }
    visible.sort((a, b) => a.dist - b.dist);
    const winners = new Set();
    for (let i = 0; i < visible.length && i < MAX_FROSTED_PROSE_CARDS; i++) {
      winners.add(visible[i].card);
    }
    for (let i = 0; i < cards.length; i++) {
      const c = cards[i];
      if (winners.has(c)) {
        if (c.getAttribute('data-hk-frosted') !== '1') c.setAttribute('data-hk-frosted', '1');
      } else if (c.hasAttribute('data-hk-frosted')) {
        c.removeAttribute('data-hk-frosted');
      }
    }
  }

  function scheduleProseFrostSync() {
    if (proseFrostRaf) return;
    proseFrostRaf = requestAnimationFrame(() => {
      proseFrostRaf = 0;
      syncProseFrostCap();
    });
  }

  // Lightweight overlay-only pass for Angular CDK menus, standalone floating menus & compact account popups (never scans main page / zero flicker)
  function tagOverlayPopups() {
    syncFullscreenControlsVisibility();
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !document.body) return;
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;

    const styleMenuPanel = (root, forcedPanel) => {
      let panel = forcedPanel || null;
      if (!panel) {
        const known = root.querySelector('[data-hk-surface="menu-panel"], .mat-mdc-menu-panel, .mdc-menu-surface, [role="menu"], [role="listbox"]');
        if (known) {
          const kr = isVisibleRect(known);
          if (kr && kr.width >= 96 && kr.height >= 36) panel = known;
        }
      }
      if (!panel) {
        const cands = root.querySelectorAll('div, section, ul, nav, mat-card, mat-list, mat-nav-list, mat-action-list');
        for (let j = 0; j < cands.length; j++) {
          const el = cands[j];
          if (el.hasAttribute('data-hk-surface')) continue;
          const r = isVisibleRect(el);
          if (!r || r.width < 96 || r.height < 36) continue;
          if (parseOpaqueNeutralBg(getComputedStyle(el).backgroundColor)) {
            panel = el;
            break;
          }
        }
      }
      if (!panel) return;
      if (panel.getAttribute('data-hk-surface') !== 'menu-panel') {
        panel.setAttribute('data-hk-surface', 'menu-panel');
      }
      const panelRect = panel.getBoundingClientRect();
      const skipSel = 'button, a, input, svg, mat-icon, [role="menuitem"], [role="menuitemcheckbox"], [role="menuitemradio"], [role="option"], [role="switch"], mat-slide-toggle';
      const innerWraps = panel.querySelectorAll('*');
      for (let k = 0; k < innerWraps.length; k++) {
        const w = innerWraps[k];
        if (w.hasAttribute('data-hk-surface')) continue;
        if (w.matches(skipSel) || w.closest(skipSel)) continue;
        const wr = w.getBoundingClientRect();
        if (wr.width < panelRect.width * 0.72 || wr.height < 36) continue;
        if (parseOpaqueNeutralBg(getComputedStyle(w).backgroundColor)) {
          w.setAttribute('data-hk-surface', 'menu-clear');
        }
      }
    };

    const overlays = document.body.querySelectorAll('.cdk-overlay-pane');
    for (let i = 0; i < overlays.length; i++) {
      const pane = overlays[i];
      const pr = pane.getBoundingClientRect();
      if (pr.width < 96 || pr.width > 560 || pr.height < 36 || pr.height > vh * 0.96) continue;
      if (pr.width >= vw * 0.5 && pr.height >= vh * 0.5) continue;

      const hasMenuItems = Boolean(pane.querySelector('[role="menuitem"], [role="menuitemcheckbox"], [role="menuitemradio"], .mat-mdc-menu-item'));
      const isAccount = !hasMenuItems && Boolean(pane.querySelector('img[src*="googleusercontent.com"], a[href*="myaccount.google.com"], a[href*="accounts.google.com"]'));
      if (isAccount) {
        const accCands = pane.querySelectorAll('div, section, mat-card');
        let inner = null;
        for (let j = 0; j < accCands.length; j++) {
          const cand = accCands[j];
          if (cand.hasAttribute('data-hk-surface')) continue;
          const r = isVisibleRect(cand);
          if (!r || r.width < 160 || r.height < 120) continue;
          if (parseOpaqueNeutralBg(getComputedStyle(cand).backgroundColor)) {
            inner = cand;
            break;
          }
        }
        if (inner) {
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
        continue;
      }

      styleMenuPanel(pane, null);
    }

    // Standalone floating menus rendered outside .cdk-overlay-pane (e.g. native [popover] or fixed [role="menu"])
    const standalone = document.body.querySelectorAll('[role="menu"], [role="listbox"], .mat-mdc-menu-panel, .mdc-menu-surface, [popover]');
    for (let i = 0; i < standalone.length; i++) {
      const el = standalone[i];
      if (OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el)) || el.closest('.cdk-overlay-pane')) continue;
      const r = isVisibleRect(el);
      if (!r || r.width < 96 || r.width > 560 || r.height < 36 || r.height > vh * 0.96) continue;
      const st = getComputedStyle(el);
      let isPopOpen = false;
      try {
        isPopOpen = el.matches(':popover-open');
      } catch (_) {}
      if (st.position !== 'fixed' && st.position !== 'absolute' && !isPopOpen) continue;
      styleMenuPanel(el, el);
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
    syncProseFrostCap();
    syncSvgSmilAnimations();
  }

  function formatToggleTitle(on) {
    return on ? '当前：紫色猫猫星轨皮肤（左键切换原版）' : '当前：原版 Gemini（点击开启星轨皮肤）';
  }

  function formatClarityPillText(val) {
    return `◇ ${CLARITY_LABELS[val] || '均衡'}`;
  }

  function setClarity(val, fromStorageSync = false, announce = false) {
    const next = normalizeClarity(val);
    currentClarity = next;
    if (document.documentElement) {
      document.documentElement.style.setProperty('--hk-bg-clarity', String(next));
    }
    try {
      localStorage.setItem(CLARITY_STORAGE_KEY, String(next));
    } catch (_) {}
    if (!fromStorageSync) {
      try {
        if (typeof chrome !== 'undefined' && chrome.storage && chrome.storage.local) {
          chrome.storage.local.set({ hakimiClarity: next });
        }
      } catch (_) {}
    }
    const label = CLARITY_LABELS[next] || '均衡';
    const clarityBtn = document.getElementById('hakimi-clarity-toggle');
    if (clarityBtn) {
      clarityBtn.textContent = formatClarityPillText(next);
      clarityBtn.setAttribute('data-hk-clarity-level', String(next));
      clarityBtn.title = `玻璃通透度：${label} ${next.toFixed(2)}（左键点击或按 Alt+Shift+C 切换）`;
    }
    const btn = document.getElementById('hakimi-theme-toggle');
    const isOn = document.documentElement && document.documentElement.classList.contains('hakimi-theme-on');
    if (btn) {
      btn.title = formatToggleTitle(isOn);
    }
    if (clarityBtn && announce && isOn) {
      clarityBtn.textContent = `◇ ${label} ${next.toFixed(2)}`;
      if (clarityNoticeTimer) clearTimeout(clarityNoticeTimer);
      clarityNoticeTimer = setTimeout(() => {
        clarityNoticeTimer = 0;
        if (clarityBtn) clarityBtn.textContent = formatClarityPillText(currentClarity);
      }, 1100);
    }
    return next;
  }

  function cycleClarity() {
    const idx = CLARITY_STEPS.indexOf(currentClarity);
    const next = CLARITY_STEPS[(idx + 1) % CLARITY_STEPS.length];
    return setClarity(next, false, true);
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
      if (clarityNoticeTimer) {
        clearTimeout(clarityNoticeTimer);
        clarityNoticeTimer = 0;
      }
      btn.textContent = on ? '✦ 星轨皮肤' : '✧ 原版';
      btn.title = formatToggleTitle(on);
    }
    if (on) {
      lastStarKey = '';
      scheduleScan();
    } else {
      syncProseFrostCap();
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
    btn.addEventListener('click', (ev) => {
      if (ev && ev.shiftKey && document.documentElement.classList.contains('hakimi-theme-on')) {
        ev.preventDefault();
        cycleClarity();
        return;
      }
      setEnabled(!document.documentElement.classList.contains('hakimi-theme-on'));
    });

    const pBtn = document.createElement('button');
    pBtn.id = 'hakimi-perf-toggle';
    pBtn.type = 'button';
    pBtn.addEventListener('click', () => {
      setPerfMode(!document.documentElement.classList.contains('hakimi-perf-mode'));
    });

    const cBtn = document.createElement('button');
    cBtn.id = 'hakimi-clarity-toggle';
    cBtn.type = 'button';
    cBtn.addEventListener('click', () => {
      if (!document.documentElement.classList.contains('hakimi-theme-on')) return;
      cycleClarity();
    });

    document.body.append(cBtn, pBtn, btn);

    setClarity(readSavedClarity(), true, false);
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
      if (ev && ev.altKey && ev.shiftKey && !ev.ctrlKey && !ev.metaKey && (ev.key === 'c' || ev.key === 'C')) {
        if (document.documentElement.classList.contains('hakimi-theme-on') && !document.documentElement.classList.contains('hakimi-perf-mode')) {
          ev.preventDefault();
          cycleClarity();
        }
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
        chrome.storage.local.get(['hakimiEnabled', 'hakimiPerfMode', 'hakimiClarity'], (res) => {
          if (typeof res.hakimiEnabled === 'boolean') {
            setEnabled(res.hakimiEnabled, true);
          }
          if (typeof res.hakimiPerfMode === 'boolean') {
            setPerfMode(res.hakimiPerfMode, true);
          }
          if (res.hakimiClarity !== undefined) {
            setClarity(res.hakimiClarity, true, false);
          }
        });
        chrome.storage.onChanged.addListener((changes, area) => {
          if (area === 'local' && changes.hakimiEnabled) {
            setEnabled(Boolean(changes.hakimiEnabled.newValue), true);
          }
          if (area === 'local' && changes.hakimiPerfMode) {
            setPerfMode(Boolean(changes.hakimiPerfMode.newValue), true);
          }
          if (area === 'local' && changes.hakimiClarity) {
            setClarity(changes.hakimiClarity.newValue, true, false);
          }
        });
      }
    } catch (_) {}

    window.__hakimiGeminiCrystal = {
      setClarity(v) { return setClarity(v, false, true); },
      cycleClarity,
      syncFrost: syncProseFrostCap,
      status() {
        const root = document.documentElement;
        return {
          enabled: root.classList.contains('hakimi-theme-on'),
          perfMode: root.classList.contains('hakimi-perf-mode'),
          clarity: currentClarity,
          aiProseTotal: document.body ? document.body.querySelectorAll('[data-hk-surface="ai-prose"]').length : 0,
          aiProseFrosted: document.body ? document.body.querySelectorAll('[data-hk-surface="ai-prose"][data-hk-frosted="1"]').length : 0,
          rightOpenP: lastStageLayout.rightOpenP,
          resizing: root.getAttribute('data-hk-resizing') === '1',
        };
      },
    };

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
    const scheduleOverlayRecheck = () => {
      requestAnimationFrame(tagOverlayPopups);
      if (overlayRecheckTimer) clearTimeout(overlayRecheckTimer);
      overlayRecheckTimer = setTimeout(() => {
        overlayRecheckTimer = 0;
        tagOverlayPopups();
      }, 150);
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
      let needGeometrySync = false;
      let hasAddedIframe = false;
      const routeChanged = location.pathname !== lastPathname;
      if (routeChanged) {
        lastPathname = location.pathname;
        lastRouteChangeTs = performance.now();
        needImmediatePrePaint = true;
        needFullscreenSync = true;
      }
      for (let i = 0; i < records.length; i++) {
        const rec = records[i];
        if (isOwnNode(rec.target)) continue;
        if (rec.type === 'attributes') {
          if (isOverlayMutation(rec.target)) {
            needOverlayTag = true;
            needFullscreenSync = true;
          } else if (
            rec.target.nodeType === 1 &&
            rec.target.matches &&
            rec.target.matches('iframe, immersive-panel, code-immersive-panel, extended-response-panel, deep-research-immersive-panel, deep-research-panel, canvas-panel, artifact-panel, bard-sidenav, mat-sidenav, [data-test-id*="immersive"], [data-hk-surface="pane"], [data-hk-surface="sidebar"]')
          ) {
            needGeometrySync = true;
            needFullscreenSync = true;
            needMainScan = true;
          }
          continue;
        }
        if (rec.type !== 'childList') continue;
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
            if (a.tagName === 'IFRAME') {
              hasAddedIframe = true;
              a.addEventListener('load', syncFullscreenControlsVisibility, { once: true });
            } else if (a.querySelectorAll) {
              const nestedFrames = a.querySelectorAll('iframe');
              if (nestedFrames.length) {
                hasAddedIframe = true;
                for (let k = 0; k < nestedFrames.length; k++) {
                  nestedFrames[k].addEventListener('load', syncFullscreenControlsVisibility, { once: true });
                }
              }
            }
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
        scheduleFullscreenControlsRecheck(420);
        if (hasAddedIframe) {
          setTimeout(syncFullscreenControlsVisibility, 260);
        }
      }
      if (needGeometrySync) {
        syncStageGeometry(false);
        startGeometryTrack(380);
      }
      // Execute BEFORE browser paint (MutationObserver microtask) so newly routed pages/cards/menus have ZERO black flash!
      if (needOverlayTag) {
        runPrePaintOverlayTag();
        scheduleOverlayRecheck();
      }
      if (needImmediatePrePaint) runPrePaintScan(routeChanged);
      else if (needMainScan) scheduleScan();
    });
    mo.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['class', 'style', 'hidden', 'aria-expanded'],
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
        scheduleFullscreenControlsRecheck(420);
        scheduleOverlayRecheck();
        startGeometryTrack(380);
        scheduleScan();
      }
    }, { passive: true, capture: true });

    window.addEventListener('scroll', () => {
      if (document.documentElement.classList.contains('hakimi-theme-on')) {
        scheduleProseFrostSync();
        if (scrollSurfaceScanTimer) clearTimeout(scrollSurfaceScanTimer);
        scrollSurfaceScanTimer = setTimeout(() => {
          scrollSurfaceScanTimer = 0;
          tagRightSplitPane();
          tagAiProseCards();
          syncProseFrostCap();
        }, 140);
      }
    }, { passive: true, capture: true });

    window.addEventListener('resize', () => {
      if (document.documentElement) {
        document.documentElement.setAttribute('data-hk-resizing', '1');
        syncProseFrostCap();
        if (resizeDefrostTimer) clearTimeout(resizeDefrostTimer);
        resizeDefrostTimer = setTimeout(() => {
          resizeDefrostTimer = 0;
          document.documentElement.removeAttribute('data-hk-resizing');
          tagAiProseCards();
          syncProseFrostCap();
        }, 180);
      }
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
