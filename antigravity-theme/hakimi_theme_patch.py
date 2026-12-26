"""Hakimi Star-Orbit Dynamic Theme & File Context Menu for Google Antigravity Desktop.

Zero third-party dependencies required (Python 3.10+ standard library only).
Features:
- Hybrid HiDPI Velvet Night Backdrop + live devicePixelRatio crisp starfield & diamond trellis
- Animated copperplate celestial chart, floating hourglass, swaying pendant, warm lantern & hero astrolabe halo
- Full lightbox / modal / dialog compatibility & clean starry UI surfaces
- Right-click any file link or path in chat to reveal in File Explorer, copy absolute path, or copy filename
- Non-destructive ASAR patching with automatic backup and byte-exact uninstall
"""
from __future__ import annotations

import base64
import hashlib
import io
import json
import math
import os
import struct
import sys
import tempfile
from pathlib import Path

from golden_hour_scene import build_golden_css, build_golden_stage_html, load_golden_art
from seasalt_scene import build_seasalt_composer_assets, build_seasalt_css, build_seasalt_drift_assets, build_seasalt_stage_html, load_seasalt_art

BEGIN = b"\n// === HAKIMI_THEME_SKIN_START ===\n"
END = b"\n// === HAKIMI_THEME_SKIN_END ===\n"
STICKER_MARKER = b"HAKIMI_MEME_STICKER_CSS_START"

SCRIPT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = SCRIPT_DIR / "assets"


def load_assets() -> dict:
    """Load pre-encoded WebP assets from ./assets (zero third-party dependencies).
    If a user places a custom <key>.png (e.g. assets/hero.png) and Pillow is installed,
    it will automatically encode the custom PNG to lossless WebP.
    """
    manifest_path = ASSETS_DIR / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"找不到素材清单：{manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assets = {}
    for key, info in manifest.items():
        custom_png = ASSETS_DIR / f"{key}.png"
        if custom_png.is_file():
            try:
                from PIL import Image
                im = Image.open(custom_png).convert("RGBA")
                max_h = 900 if key == "hero" else 360
                if im.height > max_h:
                    nw = max(1, int(round(im.width * max_h / im.height)))
                    im = im.resize((nw, max_h), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, format="WEBP", lossless=(key == "hero"), quality=92, method=4)
                assets[key] = {
                    "w": im.width,
                    "h": im.height,
                    "b64": base64.b64encode(buf.getvalue()).decode("ascii"),
                }
                print(f"已加载自定义图片：assets/{key}.png ({im.width}x{im.height})")
                continue
            except ImportError:
                print(f"[提示] 检测到自定义 assets/{key}.png，但未安装 Pillow（pip install pillow），将继续使用默认 {info['file']}")
        webp_path = ASSETS_DIR / info["file"]
        if not webp_path.is_file():
            raise FileNotFoundError(f"缺少素材文件：{webp_path}")
        assets[key] = {
            "w": int(info["w"]),
            "h": int(info["h"]),
            "b64": base64.b64encode(webp_path.read_bytes()).decode("ascii"),
        }
    return assets


def _star_points(cx: float, cy: float, n_tips: int, r_out: float, r_in: float, rot_deg: float = 0.0) -> str:
    pts = []
    step = 180.0 / n_tips
    for i in range(n_tips * 2):
        ang = math.radians(rot_deg + i * step - 90.0)
        r = r_out if i % 2 == 0 else r_in
        pts.append(f"{cx + r * math.cos(ang):.1f},{cy + r * math.sin(ang):.1f}")
    return " ".join(pts)


def build_celestial_chart_svg() -> str:
    """Exact Xiaoke v10 fine copperplate celestial chart at (704, 460), R=290 (clean open center, no solid moon)."""
    cx, cy, r = 704.0, 460.0, 290.0
    r2, r3, r4 = r * 0.84, r * 0.72, r * 0.46

    outer_parts = [
        f'<circle cx="0" cy="0" r="{r:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.46" stroke-width="0.95"/>',
        f'<circle cx="0" cy="0" r="{r-6:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.18" stroke-width="0.75"/>',
        f'<circle cx="0" cy="0" r="{r2:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.44" stroke-width="0.9"/>',
        f'<circle cx="0" cy="0" r="{r3:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.22" stroke-width="0.8"/>',
    ]

    for k in range(72):
        a = 2 * math.pi * k / 72.0
        ln = 14.0 if k % 6 == 0 else 6.0
        outer_parts.append(
            f'<line x1="{r*math.cos(a):.1f}" y1="{r*math.sin(a):.1f}" '
            f'x2="{(r+ln)*math.cos(a):.1f}" y2="{(r+ln)*math.sin(a):.1f}" '
            f'stroke="#edd5a2" stroke-opacity="0.46" stroke-width="0.9"/>'
        )

    for k in range(4):
        a = k * math.pi / 2.0
        sx, sy = (r + 22.0) * math.cos(a), (r + 22.0) * math.sin(a)
        outer_parts.append(
            f'<polygon class="hk-twinkle" style="--dur:{4.5 + k*0.7:.1f}s;--delay:{k*0.6:.1f}s" '
            f'points="{_star_points(sx, sy, 4, 7.2, 2.0)}" fill="#edd5a2" fill-opacity="0.82"/>'
        )

    zodiac_parts = []
    for k in range(12):
        a = 2 * math.pi * k / 12.0
        zodiac_parts.append(
            f'<line x1="{r3*math.cos(a):.1f}" y1="{r3*math.sin(a):.1f}" '
            f'x2="{r2*math.cos(a):.1f}" y2="{r2*math.sin(a):.1f}" '
            f'stroke="#8f8be8" stroke-opacity="0.42" stroke-width="0.85"/>'
        )
        am = a + math.pi / 12.0
        rm = (r2 + r3) / 2.0
        sx, sy = rm * math.cos(am), rm * math.sin(am)
        g = k % 3
        if g == 0:
            zodiac_parts.append(
                f'<polygon points="{_star_points(sx, sy, 4, 7.0, 2.0)}" fill="#edd5a2" fill-opacity="0.46"/>'
            )
        elif g == 1:
            zodiac_parts.append(
                f'<g fill="#edd5a2" fill-opacity="0.44">'
                f'<ellipse cx="{sx:.1f}" cy="{sy+2.0:.1f}" rx="4.0" ry="3.4"/>'
                f'<circle cx="{sx-5.0:.1f}" cy="{sy-2.8:.1f}" r="1.6"/>'
                f'<circle cx="{sx-1.6:.1f}" cy="{sy-5.0:.1f}" r="1.6"/>'
                f'<circle cx="{sx+1.6:.1f}" cy="{sy-5.0:.1f}" r="1.6"/>'
                f'<circle cx="{sx+5.0:.1f}" cy="{sy-2.8:.1f}" r="1.6"/>'
                f'</g>'
            )
        else:
            zodiac_parts.append(
                f'<path d="M {sx+1.5:.1f},{sy-5.6:.1f} A 5.8,5.8 0 1,0 {sx+1.5:.1f},{sy+5.6:.1f} '
                f'A 4.3,4.3 0 1,1 {sx+1.5:.1f},{sy-5.6:.1f} Z" fill="#edd5a2" fill-opacity="0.44"/>'
            )

    inner_dash = (
        f'<g class="hk-spin-ccw-slow">'
        f'<circle cx="0" cy="0" r="{r4:.1f}" fill="none" stroke="#8f8be8" stroke-opacity="0.44" '
        f'stroke-width="0.95" stroke-dasharray="3.2 6.8"/>'
        f'</g>'
    )

    orbits_parts = []
    for idx, (rx, ry, rot, dur, col) in enumerate([
        (r * 0.95, r * 0.36, -18, 44, "#edd5a2"),
        (r * 0.80, r * 0.30, 24, 62, "#e896dc"),
    ]):
        path_d = f"M {-rx:.1f},0 A {rx:.1f},{ry:.1f} 0 1,0 {rx:.1f},0 A {rx:.1f},{ry:.1f} 0 1,0 {-rx:.1f},0"
        orbits_parts.append(
            f'<g transform="rotate({rot})">'
            f'<path d="{path_d}" fill="none" stroke="#8f8be8" stroke-opacity="0.34" stroke-width="0.9" stroke-dasharray="4.5 4.5"/>'
            f'<circle r="4.0" fill="{col}" fill-opacity="0.78">'
            f'  <animateMotion dur="{dur}s" begin="{-idx*17}s" repeatCount="indefinite" path="{path_d}"/>'
            f'</circle>'
            f'</g>'
        )

    # 7-phase moon arc along lower inner chart
    moon_phases = []
    rp = r * 0.60
    for i in range(7):
        a = math.radians(40.0 + i * 16.7)
        mx, my = rp * math.cos(a), rp * math.sin(a)
        rr = 8.0
        f = i / 6.0
        sh = (f * 2.0 - 1.0) * rr * 1.95
        clip_id = f"hk-mp-{i}"
        moon_phases.append(
            f'<defs><clipPath id="{clip_id}"><circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}"/></clipPath></defs>'
            f'<g opacity="0.84">'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="#f3e6c8" fill-opacity="0.54"/>'
            f'<circle cx="{mx+sh:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="#1a1836" clip-path="url(#{clip_id})"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{rr:.1f}" fill="none" stroke="#f3e6c8" stroke-opacity="0.48" stroke-width="0.85"/>'
            f'</g>'
        )

    # Ringed pink planet on upper-right orbit
    px, py = r * 0.62, -r * 0.42
    ringed_planet = (
        f'<g class="hk-planet-bob" transform="translate({px:.1f}, {py:.1f})">'
        f'<path d="M -25,0 A 25,6.8 0 0,1 25,0" transform="rotate(-14)" fill="none" stroke="#edd5a2" stroke-opacity="0.45" stroke-width="1.2"/>'
        f'<circle cx="0" cy="0" r="11.5" fill="#e896dc" fill-opacity="0.62"/>'
        f'<circle cx="-3.5" cy="-3.5" r="4.8" fill="#ffe6fa" fill-opacity="0.34"/>'
        f'<path d="M 25,0 A 25,6.8 0 0,1 -25,0" transform="rotate(-14)" fill="none" stroke="#edd5a2" stroke-opacity="0.80" stroke-width="1.45"/>'
        f'</g>'
    )

    return (
        f'<g transform="translate({cx:.0f}, {cy:.0f})">'
        f'<g class="hk-spin-cw-ultra">{"".join(outer_parts)}{"".join(zodiac_parts)}</g>'
        f'{inner_dash}'
        f'{"".join(orbits_parts)}'
        f'{"".join(moon_phases)}'
        f'{ringed_planet}'
        f'</g>'
    )


def build_astrolabe_svg_inner() -> str:
    """Original live architectural astrolabe halo centered at (0,0), radius ~310."""
    parts = [
        '<circle cx="0" cy="0" r="222" fill="#8a86dc" fill-opacity="0.10"/>',
        '<circle cx="0" cy="0" r="272" fill="none" stroke="#f4dca8" stroke-opacity="0.62" stroke-width="1.7"/>',
        '<circle cx="0" cy="0" r="294" fill="none" stroke="#98e0f5" stroke-opacity="0.48" stroke-width="2.1" stroke-dasharray="320 70 280 85"/>',
        '<circle cx="0" cy="0" r="318" fill="none" stroke="#eb96de" stroke-opacity="0.42" stroke-width="1.4" stroke-dasharray="420 90 200 70"/>',
        '<circle cx="0" cy="0" r="236" fill="none" stroke="#98e0f5" stroke-opacity="0.38" stroke-width="1.2" stroke-dasharray="280 95"/>',
    ]
    for i in range(72):
        ang = math.radians(i * 5.0)
        px, py = 283 * math.cos(ang), 283 * math.sin(ang)
        dr = 2.3 if i % 3 == 0 else 1.2
        col = "#f4dca8" if i % 2 == 0 else "#98e0f5"
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{dr}" fill="{col}" fill-opacity="0.76"/>')

    for i in range(72):
        ang = math.radians(i * 5.0)
        major = (i % 6 == 0)
        mid = (i % 3 == 0) and not major
        r0 = 324
        r1 = 398 if major else (368 if mid else 346)
        col = "#f4dca8" if (major or mid) else "#98e0f5"
        op = 0.72 if major else (0.50 if mid else 0.30)
        sw = 1.7 if major else (1.2 if mid else 0.9)
        parts.append(
            f'<line x1="{r0*math.cos(ang):.1f}" y1="{r0*math.sin(ang):.1f}" '
            f'x2="{r1*math.cos(ang):.1f}" y2="{r1*math.sin(ang):.1f}" '
            f'stroke="{col}" stroke-opacity="{op}" stroke-width="{sw}"/>'
        )
        if major:
            sx, sy = (r1 + 10) * math.cos(ang), (r1 + 10) * math.sin(ang)
            parts.append(f'<polygon points="{_star_points(sx, sy, 4, 7.8, 2.1)}" fill="#f4dca8" fill-opacity="0.86"/>')
    return "".join(parts)


def build_theme_css() -> str:
    return """/* Hakimi Star-Orbit + Golden Hour Multi-Theme Suite (100% Isolated Themes) */
/* Keep html & body transparent so Antigravity's native WebContentsView browser punch-through stays visible */
html.hakimi-theme-on,
html.hakimi-theme-on body {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-skin-star #hakimi-theme-stage {
  background: #100f25 !important;
  background-color: #100f25 !important;
}

#hakimi-theme-stage {
  position: fixed !important;
  z-index: 0 !important;
  pointer-events: none !important;
  overflow: hidden !important;
  container-type: size;
  background: transparent;
  opacity: 0;
  visibility: hidden;
  transition: opacity 0.32s ease;
}
html.hakimi-theme-on #hakimi-theme-stage {
  opacity: 1;
  visibility: visible;
}

#hakimi-top-chrome-bg {
  position: fixed !important;
  top: 0;
  left: 0;
  right: 0;
  height: 48px;
  z-index: 0 !important;
  pointer-events: none !important;
  display: none;
}
html.hakimi-theme-on #hakimi-top-chrome-bg {
  display: block;
}
html.hakimi-skin-star #hakimi-top-chrome-bg {
  background: #13122b !important;
  border-bottom: 1px solid rgba(186, 174, 240, 0.14);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-top-chrome-bg {
  background: #1c1511 !important;
  border-bottom: 1px solid rgba(217, 168, 74, 0.16);
}
html.hakimi-light-ui #hakimi-top-chrome-bg {
  background: var(--gh-day-bg) !important;
  border-bottom: 1px solid var(--gh-day-border);
}

#hakimi-stage-star {
  position: absolute;
  inset: 0;
  display: none;
  pointer-events: none;
  overflow: hidden;
}
html.hakimi-skin-star #hakimi-stage-star {
  display: block;
}

/* Smooth velvet base canvas + native HiDPI DPR crisp starfield/trellis canvas */
#hakimi-theme-stage .hk-bg-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  display: block;
  z-index: 0;
}
#hakimi-theme-stage .hk-stars-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  z-index: 1;
}

#hakimi-theme-stage .hk-svg-bg,
#hakimi-theme-stage .hk-svg-frame {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
#hakimi-theme-stage .hk-svg-bg { z-index: 1; }
#hakimi-theme-stage .hk-props-layer {
  position: absolute;
  inset: 0;
  z-index: 2;
}
#hakimi-theme-stage .hk-bokeh-layer {
  position: absolute;
  inset: 0;
  z-index: 4;
  pointer-events: none;
}
/* Soft feather-edged starry reading veil under chat text column (clean velvet tint, zero murkiness) */
#hakimi-theme-stage .hk-reading-veil {
  position: absolute;
  left: 50%;
  top: 16px;
  bottom: 16px;
  width: min(850px, 66cqw);
  transform: translateX(-50%);
  z-index: 4;
  pointer-events: none;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(14, 13, 34, 0.34) 12%,
    rgba(14, 13, 34, 0.44) 50%,
    rgba(14, 13, 34, 0.34) 88%,
    transparent 100%
  );
  -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
  mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
}
#hakimi-theme-stage .hk-svg-frame { z-index: 5; }

#hakimi-theme-stage .hk-prop {
  position: absolute;
  display: block;
  pointer-events: none;
}

/* Top-left ribbon + gentle breeze sway */
#hakimi-theme-stage .hk-ribbon {
  left: 1.2cqw;
  top: 1.4cqh;
  height: min(19cqh, 13.5cqw);
  width: auto;
  transform-origin: 18% 12%;
  animation: hk-ribbon-sway 7.9s ease-in-out -1.4s infinite;
  will-change: transform;
  filter: drop-shadow(0 0 8px rgba(146, 144, 236, 0.24));
}

/* Top-right pendant + gentle wind sway */
#hakimi-theme-stage .hk-pendant-wrap {
  position: absolute;
  right: 1.8cqw;
  top: 1.2cqh;
  transform-origin: 50% 0%;
  animation: hk-pendant-sway 7.3s ease-in-out infinite;
  will-change: transform;
}
#hakimi-theme-stage .hk-pendant-cord {
  position: absolute;
  left: 50%;
  top: -1.6cqh;
  width: 1.4px;
  height: 2.2cqh;
  margin-left: -0.7px;
  background: linear-gradient(180deg, rgba(242, 218, 166, 0.55), rgba(242, 218, 166, 0.92));
}
#hakimi-theme-stage .hk-pendant {
  position: relative;
  height: min(23cqh, 15.8cqw);
  width: auto;
  display: block;
  filter: drop-shadow(0 0 9px rgba(232, 150, 220, 0.22));
}

/* Left-middle floating hourglass vignette (tucks & softens when right pane narrows chat stage) */
#hakimi-theme-stage .hk-hourglass-unit {
  position: absolute;
  left: calc(12.8cqw - var(--hk-right-open-p, 0) * 6.2cqw);
  top: 52cqh;
  width: calc(min(21cqh, 14.5cqw) * (1 - var(--hk-right-open-p, 0) * 0.16));
  height: calc(min(21cqh, 14.5cqw) * (1 - var(--hk-right-open-p, 0) * 0.16));
  opacity: calc(1 - var(--hk-right-open-p, 0) * 0.62);
  transform: translate(-50%, -50%);
  pointer-events: none;
  transition: left 0.28s ease, opacity 0.28s ease;
}
#hakimi-theme-stage .hk-hg-thread {
  position: absolute;
  left: 50%;
  bottom: 100%;
  width: 1px;
  height: min(11cqh, 8cqw);
  margin-left: -0.5px;
  background: linear-gradient(180deg, rgba(237, 213, 162, 0.20), rgba(237, 213, 162, 0.62));
}
#hakimi-theme-stage .hk-hg-anchor-star {
  position: absolute;
  left: 50%;
  bottom: calc(100% + min(11cqh, 8cqw) - 7px);
  width: 14px;
  height: 14px;
  transform: translateX(-50%);
}
#hakimi-theme-stage .hk-hg-glow {
  position: absolute;
  inset: -4%;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(143, 139, 232, 0.16) 0%, rgba(143, 139, 232, 0.04) 48%, transparent 72%);
  animation: hk-aura-breathe 6.0s ease-in-out infinite;
  will-change: opacity, transform;
}
#hakimi-theme-stage .hk-hg-ring {
  position: absolute;
  inset: -10%;
  width: 120%;
  height: 120%;
  overflow: visible;
}
#hakimi-theme-stage .hk-hourglass {
  position: absolute;
  left: 50%;
  top: 50%;
  height: 82%;
  width: auto;
  transform: translate(-50%, -50%);
  animation: hk-hg-float 6.7s ease-in-out infinite;
  will-change: transform;
}

/* Bottom-left sleeping starry cat & warm breathing lantern (scaled down clear of composer) */
#hakimi-theme-stage .hk-bl-group {
  position: absolute;
  left: 1.5cqw;
  bottom: 1.8cqh;
  display: flex;
  align-items: flex-end;
  gap: 0.85cqw;
}
#hakimi-theme-stage .hk-cat {
  position: relative;
  height: min(18.2cqh, 12.0cqw);
  width: auto;
  transform-origin: 50% 85%;
  animation: hk-cat-breathe 5.9s ease-in-out infinite;
  filter: drop-shadow(0 0 8px rgba(156, 140, 224, 0.20));
  will-change: transform;
}
#hakimi-theme-stage .hk-lantern-wrap {
  position: relative;
  margin-bottom: 0.25cqh;
}
#hakimi-theme-stage .hk-lantern-glow {
  position: absolute;
  left: 50%;
  top: 56%;
  width: min(16cqh, 11cqw);
  height: min(16cqh, 11cqw);
  transform: translate(-50%, -50%);
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 232, 180, 0.30) 0%, rgba(237, 213, 162, 0.09) 45%, transparent 72%);
  animation: hk-lantern-breathe 5.4s ease-in-out infinite;
  will-change: opacity, transform;
}
#hakimi-theme-stage .hk-lantern {
  position: relative;
  height: min(14.2cqh, 9.4cqw);
  width: auto;
}

/* Unified Hero Unit (L4): Hero + Back Astrolabe Halo + 3D Prism Satellite Rings share EXACT 714x828 viewBox */
#hakimi-theme-stage .hk-hero-unit {
  position: absolute;
  right: calc(-0.6cqw - var(--hk-right-open-p, 0) * 0.6cqw);
  bottom: -4px;
  height: calc(min(66cqh, 44cqw) * (1 - var(--hk-right-open-p, 0) * 0.12));
  aspect-ratio: 714 / 828;
  z-index: 3;
  overflow: visible;
  transform-origin: 60% 90%;
  animation: hk-hero-float 7.1s ease-in-out infinite;
  will-change: transform;
}
#hakimi-theme-stage .hk-hero-unit > svg,
#hakimi-theme-stage .hk-hero-unit > canvas,
#hakimi-theme-stage .hk-hero-unit > .hk-hero-rig {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
#hakimi-theme-stage .hk-halo-back { z-index: 1; overflow: visible; }
#hakimi-theme-stage .hk-hero {
  z-index: 2;
  filter: none;
}
#hakimi-theme-stage .hk-hero-rig .hk-hero-layer,
#hakimi-theme-stage .hk-hero-rig canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
  pointer-events: none;
}
/* Hakimi 8-Layer Studio Live2D Rig (4x AA, despeckled, completed hidden anatomy, coprime periods) */
#hakimi-theme-stage .hk-hero-back-l { transform-origin: 36.41% 39.25%; animation: hk-hair-back-l 6.7s ease-in-out -1.6s infinite; }
#hakimi-theme-stage .hk-hero-back-r { transform-origin: 66.95% 30.19%; animation: hk-hair-back-r 7.3s ease-in-out -2.4s infinite; }
#hakimi-theme-stage .hk-hero-head-group { transform-origin: 50.14% 36.71%; animation: hk-head-tilt 5.9s ease-in-out -0.9s infinite; }
#hakimi-theme-stage .hk-hero-ear-l { transform-origin: 38.38% 17.87%; animation: hk-ear-l-twitch 7.9s ease-in-out -0.4s infinite; }
#hakimi-theme-stage .hk-hero-ear-r { transform-origin: 59.38% 11.59%; animation: hk-ear-r-twitch 8.9s ease-in-out -2.3s infinite; }
#hakimi-theme-stage .hk-hero-rig.hk-hero-alert .hk-hero-ear-l { animation: hk-ear-l-alert 0.82s cubic-bezier(0.22, 1, 0.36, 1) 1; }
#hakimi-theme-stage .hk-hero-rig.hk-hero-alert .hk-hero-ear-r { animation: hk-ear-r-alert 0.82s cubic-bezier(0.22, 1, 0.36, 1) 0.04s 1; }
#hakimi-theme-stage .hk-hero-rig.hk-hero-alert .hk-hero-ahoge { animation: hk-ahoge-alert 0.78s cubic-bezier(0.22, 1, 0.36, 1) 1; }
#hakimi-theme-stage .hk-hero-ahoge { transform-origin: 46.22% 9.18%; animation: hk-ahoge-bob 3.7s ease-in-out -0.5s infinite; }
#hakimi-theme-stage .hk-hero-front-lock { transform-origin: 64.15% 28.02%; animation: hk-front-lock-sway 5.3s ease-in-out -1.7s infinite; }
#hakimi-theme-stage .hk-halo-front { z-index: 3; overflow: visible; }

/* Foreground depth bokeh orbs (zero-blur feathered radial gradient) */
#hakimi-theme-stage .hk-bokeh {
  position: absolute;
  border-radius: 50%;
  filter: none;
  animation: hk-bokeh-drift var(--dur, 12s) ease-in-out var(--delay, 0s) infinite;
  will-change: transform, opacity;
}

/* Smooth GPU Animations */
#hakimi-theme-stage .hk-spin-cw-ultra {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-cw 260s linear infinite;
}
#hakimi-theme-stage .hk-spin-ccw-slow {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-ccw 170s linear infinite;
}
#hakimi-theme-stage .hk-spin-cw-mid {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-cw 95s linear infinite;
}
#hakimi-theme-stage .hk-spin-ccw {
  transform-box: fill-box;
  transform-origin: center;
  animation: hk-rot-ccw 115s linear infinite;
}
#hakimi-theme-stage .hk-twinkle {
  animation: hk-star-twinkle var(--dur, 4.6s) ease-in-out var(--delay, 0s) infinite;
}
#hakimi-theme-stage .hk-planet-bob {
  animation: hk-planet-float 7.5s ease-in-out infinite;
}
#hakimi-theme-stage .hk-orbit-dash {
  animation: hk-dash-flow 15s linear infinite;
}
#hakimi-theme-stage .hk-orbit-sway {
  animation: hk-ring-pulse 7.2s ease-in-out infinite;
}
#hakimi-theme-stage .hk-hero-aura {
  animation: hk-hero-aura-pulse 6.4s ease-in-out infinite;
}
#hakimi-theme-stage .hk-meteor {
  position: absolute;
  top: 22%;
  left: 56%;
  z-index: 2;
  width: 170px;
  height: 1.8px;
  background: linear-gradient(90deg, transparent 0%, rgba(243, 230, 200, 0.72) 72%, #fffaf0 100%);
  border-radius: 999px;
  transform: rotate(-22deg) translate3d(120px, 0, 0);
  opacity: 0;
  animation: hk-meteor-fly 12s ease-in-out 2.2s infinite;
  will-change: transform, opacity;
}

@keyframes hk-rot-cw { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
@keyframes hk-rot-ccw { from { transform: rotate(360deg); } to { transform: rotate(0deg); } }
@keyframes hk-hero-float {
  0%, 100% { transform: translate3d(0, 0px, 0) rotate(0deg); }
  50% { transform: translate3d(0, -4px, 0) rotate(-0.42deg); }
}
@keyframes hk-hair-back-l {
  0%, 100% { transform: rotate(-2.1deg); }
  50% { transform: rotate(2.4deg); }
}
@keyframes hk-hair-back-r {
  0%, 100% { transform: rotate(2.1deg); }
  50% { transform: rotate(-2.3deg); }
}
@keyframes hk-head-tilt {
  0%, 100% { transform: rotate(-0.85deg); }
  50% { transform: rotate(0.95deg); }
}
@keyframes hk-ear-l-twitch {
  0%, 100% { transform: rotate(0deg) scale(1, 1); }
  16% { transform: rotate(-1.4deg) scale(1.005, 0.99); }
  29% { transform: rotate(0.9deg) scale(0.996, 1.01); }
  36% { transform: rotate(0deg) scale(1, 1); }
  38.5% { transform: rotate(-7.6deg) scale(1.035, 0.90); }
  41.2% { transform: rotate(1.8deg) scale(0.985, 1.024); }
  43.8% { transform: rotate(-4.5deg) scale(1.02, 0.94); }
  46.5% { transform: rotate(0.9deg) scale(0.995, 1.01); }
  49.5% { transform: rotate(0deg) scale(1, 1); }
  74% { transform: rotate(1.7deg) scale(0.99, 1.016); }
  84% { transform: rotate(-0.8deg) scale(1.003, 0.995); }
}
@keyframes hk-ear-r-twitch {
  0%, 100% { transform: rotate(0deg) scale(1, 1); }
  22% { transform: rotate(1.4deg) scale(1.005, 0.99); }
  40% { transform: rotate(-1.2deg) scale(0.998, 0.992); }
  57% { transform: rotate(0deg) scale(1, 1); }
  59.5% { transform: rotate(7.2deg) scale(1.03, 0.91); }
  62.5% { transform: rotate(-1.8deg) scale(0.992, 0.994); }
  65.2% { transform: rotate(4.2deg) scale(1.018, 0.95); }
  68% { transform: rotate(-0.6deg) scale(1, 0.998); }
  71% { transform: rotate(0deg) scale(1, 1); }
  88% { transform: rotate(1.5deg) scale(1.006, 0.988); }
}
@keyframes hk-ear-l-alert {
  0% { transform: rotate(0deg) scale(1, 1); }
  18% { transform: rotate(-8.0deg) scale(1.038, 0.895); }
  40% { transform: rotate(2.1deg) scale(0.984, 1.026); }
  62% { transform: rotate(-4.6deg) scale(1.02, 0.94); }
  82% { transform: rotate(0.8deg) scale(0.995, 1.01); }
  100% { transform: rotate(0deg) scale(1, 1); }
}
@keyframes hk-ear-r-alert {
  0% { transform: rotate(0deg) scale(1, 1); }
  18% { transform: rotate(7.6deg) scale(1.032, 0.905); }
  42% { transform: rotate(-1.9deg) scale(0.992, 0.994); }
  64% { transform: rotate(4.2deg) scale(1.018, 0.95); }
  84% { transform: rotate(-0.6deg) scale(1, 0.998); }
  100% { transform: rotate(0deg) scale(1, 1); }
}
@keyframes hk-ahoge-alert {
  0% { transform: rotate(0deg); }
  22% { transform: rotate(7.5deg); }
  50% { transform: rotate(-5.5deg); }
  76% { transform: rotate(3.2deg); }
  100% { transform: rotate(0deg); }
}
@keyframes hk-ahoge-bob {
  0%, 100% { transform: rotate(-3.2deg); }
  50% { transform: rotate(4.0deg); }
}
@keyframes hk-front-lock-sway {
  0%, 100% { transform: rotate(-1.4deg); }
  50% { transform: rotate(1.6deg); }
}
@keyframes hk-hg-float {
  0%, 100% { transform: translate(-50%, -50%) translateY(0px) rotate(-0.8deg); }
  50% { transform: translate(-50%, -50%) translateY(-6px) rotate(0.8deg); }
}
@keyframes hk-aura-breathe {
  0%, 100% { opacity: 0.65; transform: scale(0.95); }
  50% { opacity: 1.0; transform: scale(1.06); }
}
@keyframes hk-hero-aura-pulse {
  0%, 100% { opacity: 0.80; }
  50% { opacity: 1.0; }
}
@keyframes hk-cat-breathe {
  0%, 100% { transform: scaleY(1) scaleX(1); }
  50% { transform: scaleY(1.022) scaleX(0.992); }
}
@keyframes hk-pendant-sway {
  0%, 100% { transform: rotate(-2.2deg); }
  50% { transform: rotate(2.2deg); }
}
@keyframes hk-lantern-breathe {
  0%, 100% { opacity: 0.68; transform: translate(-50%, -50%) scale(0.94); }
  50% { opacity: 1.0; transform: translate(-50%, -50%) scale(1.08); }
}
@keyframes hk-star-twinkle {
  0%, 100% { opacity: 0.66; }
  50% { opacity: 1.0; }
}
@keyframes hk-planet-float {
  0%, 100% { opacity: 0.86; }
  50% { opacity: 1.0; }
}
@keyframes hk-ribbon-sway {
  0%, 100% { transform: rotate(-1.6deg) translate3d(0, 0, 0); }
  50% { transform: rotate(2.1deg) translate3d(1.5px, 1px, 0); }
}
@keyframes hk-bokeh-drift {
  0%, 100% { transform: translate3d(0, 0px, 0) scale(1); opacity: 0.55; }
  50% { transform: translate3d(6px, -14px, 0) scale(1.06); opacity: 0.90; }
}
@keyframes hk-dash-flow {
  from { stroke-dashoffset: 0; }
  to { stroke-dashoffset: -160; }
}
@keyframes hk-ring-pulse {
  0%, 100% { opacity: 0.88; }
  50% { opacity: 1.0; }
}
@keyframes hk-meteor-fly {
  0%, 82% { opacity: 0; transform: rotate(-22deg) translate3d(130px, 0, 0); }
  88% { opacity: 0.92; }
  94% { opacity: 0; transform: rotate(-22deg) translate3d(-240px, 0, 0); }
  100% { opacity: 0; transform: rotate(-22deg) translate3d(-240px, 0, 0); }
}

@media (prefers-reduced-motion: reduce) {
  #hakimi-theme-stage .hk-spin-cw-ultra,
  #hakimi-theme-stage .hk-spin-ccw-slow,
  #hakimi-theme-stage .hk-spin-cw-mid,
  #hakimi-theme-stage .hk-spin-ccw,
  #hakimi-theme-stage .hk-hero-unit,
  #hakimi-theme-stage .hk-hero-back-l,
  #hakimi-theme-stage .hk-hero-back-r,
  #hakimi-theme-stage .hk-hero-head-group,
  #hakimi-theme-stage .hk-hero-ear-l,
  #hakimi-theme-stage .hk-hero-ear-r,
  #hakimi-theme-stage .hk-hero-ahoge,
  #hakimi-theme-stage .hk-hero-front-lock,
  #hakimi-theme-stage .hk-hourglass,
  #hakimi-theme-stage .hk-hg-glow,
  #hakimi-theme-stage .hk-cat,
  #hakimi-theme-stage .hk-ribbon,
  #hakimi-theme-stage .hk-pendant-wrap,
  #hakimi-theme-stage .hk-lantern-glow,
  #hakimi-theme-stage .hk-twinkle,
  #hakimi-theme-stage .hk-planet-bob,
  #hakimi-theme-stage .hk-orbit-dash,
  #hakimi-theme-stage .hk-orbit-sway,
  #hakimi-theme-stage .hk-hero-aura,
  #hakimi-theme-stage .hk-bokeh,
  #hakimi-theme-stage .hk-meteor {
    animation: none !important;
  }
  #hakimi-theme-stage .hk-meteor { display: none !important; }
}

/* Keep ONLY the main app root layered above stage (NEVER touch position:fixed portals/lightboxes/dialogs!) */
html.hakimi-theme-on [data-hk-app-root="1"] {
  position: relative;
  z-index: 1;
}

/* Transparent main chat stage & fade masks */
html.hakimi-theme-on [data-hk-surface="stage"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-theme-on [data-hk-surface="fade"] {
  background: transparent !important;
  background-color: transparent !important;
  background-image: none !important;
}

/* Top bars, tab bars, window controls: unified deep starry-indigo (Star-Orbit ONLY) */
html.hakimi-skin-star [data-hk-surface="chrome"] {
  background: #13122b !important;
  background-color: #13122b !important;
  border-color: rgba(186, 174, 240, 0.14) !important;
}
html.hakimi-skin-star [data-hk-surface="chrome-btn"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-skin-star [data-hk-surface="chrome-btn"]:hover {
  background: rgba(136, 132, 224, 0.24) !important;
}

/* Left sidebar & its sticky section headers / active row (Star-Orbit ONLY) */
html.hakimi-skin-star [data-hk-surface="sidebar"] {
  background: linear-gradient(180deg, #13122b 0%, #171534 100%) !important;
  background-color: #14132e !important;
  border-right: 1px solid rgba(186, 174, 240, 0.16) !important;
}
html.hakimi-skin-star [data-hk-surface="sidebar-row"] {
  background: rgba(26, 24, 58, 0.56) !important;
  background-color: rgba(26, 24, 58, 0.56) !important;
}
html.hakimi-skin-star [data-hk-surface="sidebar-active"] {
  background: linear-gradient(90deg, rgba(108, 96, 212, 0.44), rgba(146, 108, 216, 0.28)) !important;
  background-color: rgba(104, 92, 206, 0.38) !important;
  border: 1px solid rgba(240, 216, 166, 0.52) !important;
  box-shadow: inset 3px 0 0 rgba(244, 220, 168, 0.85), 0 4px 14px rgba(10, 8, 30, 0.30) !important;
}

/* Right embedded webview/preview & virtualized code editor pane (Star-Orbit ONLY) */
html.hakimi-skin-star {
  --background: #100f25 !important;
  --body-background: #100f25 !important;
  --content: #14132e !important;
  --shell: #121129 !important;
  --shell-canvas: #121129 !important;
  --sidebar: #13122b !important;
  --card: #1a183b !important;
  --muted: #1b193d !important;
  --secondary: #23204c !important;
  --onyx-frame: #13122b !important;
  --onyx-well: #111026 !important;
  --onyx-raised: #1a183b !important;
  --color-background: #100f25 !important;
  --color-card: #1a183b !important;
  --color-muted: #1b193d !important;
  --color-secondary: #23204c !important;
  --editor-line-number-foreground: #746da3 !important;
  --editor-code-block-background: #1a183b !important;
  --vscode-editor-background: #14132e !important;
  --vscode-editorGutter-background: #111026 !important;
  --vscode-breadcrumb-background: #13122b !important;
}
html.hakimi-skin-star [data-hk-surface="pane"] {
  background: #13122b !important;
  background-color: #13122b !important;
  border-color: rgba(186, 174, 240, 0.16) !important;
  border-left: 1px solid rgba(186, 174, 240, 0.16) !important;
}
html.hakimi-skin-star .monaco-editor,
html.hakimi-skin-star .monaco-editor-background,
html.hakimi-skin-star .monaco-editor .inputarea.ime-input,
html.hakimi-skin-star :has(> .monaco-editor) {
  background: #14132e !important;
  background-color: #14132e !important;
}
html.hakimi-skin-star .monaco-editor .margin {
  background: #111026 !important;
  background-color: #111026 !important;
}
html.hakimi-skin-star .monaco-editor .view-overlays .current-line {
  background-color: rgba(143, 139, 232, 0.10) !important;
  border-color: rgba(186, 174, 240, 0.14) !important;
}
html.hakimi-skin-star .monaco-editor .line-numbers {
  color: #746da3 !important;
}
html.hakimi-skin-star .monaco-editor .line-numbers.active-line-number {
  color: #edd5a2 !important;
}

/* Elevated Composer Box: nebula-violet frosted glass + luminous champagne-gold border (Star-Orbit ONLY) */
html.hakimi-skin-star [data-hk-surface="composer"] {
  background: linear-gradient(155deg, rgba(30, 28, 72, 0.86), rgba(20, 18, 50, 0.90)) !important;
  background-color: rgba(26, 24, 62, 0.88) !important;
  backdrop-filter: blur(16px) saturate(1.2);
  border: 1.5px solid rgba(236, 212, 162, 0.52) !important;
  outline: none !important;
  box-shadow:
    0 0 0 1px rgba(156, 148, 244, 0.24),
    0 10px 30px rgba(7, 6, 20, 0.54),
    inset 0 1px 0 rgba(244, 224, 186, 0.18) !important;
  transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
html.hakimi-skin-star [data-hk-surface="composer"]:focus-within {
  border-color: rgba(244, 220, 168, 0.86) !important;
  box-shadow:
    0 0 0 1px rgba(244, 220, 168, 0.30),
    0 0 24px rgba(156, 148, 244, 0.28),
    0 10px 32px rgba(7, 6, 20, 0.60) !important;
}
html.hakimi-skin-star [data-hk-surface="composer"] > div {
  border-color: rgba(186, 174, 240, 0.18) !important;
}

/* Dark floating cards, popovers, queued messages, background-task popups -> starry violet glass (Star-Orbit ONLY) */
html.hakimi-skin-star [data-hk-surface="card"] {
  background: rgba(24, 22, 56, 0.88) !important;
  background-color: rgba(24, 22, 56, 0.88) !important;
  border: 1px solid rgba(196, 184, 248, 0.26) !important;
  backdrop-filter: blur(14px) saturate(1.15);
  box-shadow: 0 8px 26px rgba(7, 6, 22, 0.50) !important;
}

/* User message bubble: starry violet-lavender glass (Star-Orbit ONLY) */
html.hakimi-skin-star [data-hk-surface="bubble"] {
  background: rgba(46, 42, 98, 0.82) !important;
  background-color: rgba(46, 42, 98, 0.82) !important;
  border: 1px solid rgba(208, 196, 252, 0.36) !important;
  backdrop-filter: blur(10px);
}

/* Top-right theme control pills */
#hakimi-theme-controls {
  position: fixed;
  top: 12px;
  right: 224px;
  z-index: 99999;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  -webkit-app-region: no-drag;
}
#hakimi-theme-toggle,
#hakimi-golden-mode-toggle,
#hakimi-perf-toggle {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 24px;
  padding: 0 10px;
  border-radius: 999px;
  border: 1px solid rgba(236, 212, 162, 0.34);
  background: rgba(20, 18, 46, 0.68);
  color: rgba(244, 228, 198, 0.90);
  font-size: 11.5px;
  line-height: 1;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  cursor: pointer;
  opacity: 0.52;
  transition: opacity 0.2s ease, background 0.2s ease, border-color 0.2s ease, color 0.2s ease;
  backdrop-filter: blur(8px);
  user-select: none;
  -webkit-app-region: no-drag;
}
#hakimi-golden-mode-toggle,
#hakimi-perf-toggle {
  display: none;
  padding: 0 9px;
}
html.hakimi-skin-golden #hakimi-golden-mode-toggle,
html.hakimi-theme-on #hakimi-perf-toggle {
  display: inline-flex;
}
#hakimi-theme-controls:hover #hakimi-theme-toggle,
#hakimi-theme-controls:hover #hakimi-golden-mode-toggle,
#hakimi-theme-controls:hover #hakimi-perf-toggle {
  opacity: 0.96;
}
#hakimi-theme-toggle:hover,
#hakimi-golden-mode-toggle:hover,
#hakimi-perf-toggle:hover {
  opacity: 1;
  background: rgba(28, 25, 64, 0.94);
  border-color: rgba(244, 220, 168, 0.72);
}
html.hakimi-perf-mode #hakimi-perf-toggle {
  border-color: rgba(244, 220, 168, 0.74);
  color: #fff4d6;
  opacity: 0.82;
}
/* Golden Night pill styling */
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-theme-toggle,
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-golden-mode-toggle,
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-perf-toggle {
  border-color: rgba(217, 168, 74, 0.42);
  background: rgba(35, 27, 22, 0.76);
  color: rgba(244, 235, 225, 0.92);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-theme-toggle:hover,
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-golden-mode-toggle:hover,
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-perf-toggle:hover {
  background: rgba(52, 36, 26, 0.95);
  border-color: rgba(229, 115, 58, 0.80);
}
html.hakimi-skin-golden.hakimi-golden-dark.hakimi-perf-mode #hakimi-perf-toggle {
  border-color: rgba(229, 115, 58, 0.78);
  color: #ffe8cf;
}
/* Light UI pill styling (shared by Golden Day & Seasalt, driven by --gh-day-* variables) */
html.hakimi-light-ui #hakimi-theme-toggle,
html.hakimi-light-ui #hakimi-golden-mode-toggle,
html.hakimi-light-ui #hakimi-perf-toggle {
  border-color: var(--gh-day-border-strong);
  background: var(--gh-day-card-glass);
  color: var(--gh-day-ink-2);
  opacity: 0.78;
}
html.hakimi-light-ui #hakimi-theme-toggle:hover,
html.hakimi-light-ui #hakimi-golden-mode-toggle:hover,
html.hakimi-light-ui #hakimi-perf-toggle:hover {
  opacity: 1;
  background: var(--gh-day-card);
  border-color: var(--gh-day-accent);
  color: var(--gh-day-ink);
}
html.hakimi-light-ui.hakimi-perf-mode #hakimi-perf-toggle {
  border-color: var(--gh-day-accent);
  color: var(--gh-day-accent);
  background: var(--gh-day-card);
}

/* Window blur / hidden auto-pause (background 0% GPU) */
html.hakimi-window-idle #hakimi-theme-stage,
html.hakimi-window-idle #hakimi-theme-stage * {
  animation-play-state: paused !important;
}

/* Performance Mode (⚡ 性能): zero animations, zero SMIL, zero real-time backdrop blur & drop-shadow filters */
html.hakimi-perf-mode #hakimi-theme-stage,
html.hakimi-perf-mode #hakimi-theme-stage * {
  animation: none !important;
  will-change: auto !important;
}
html.hakimi-perf-mode #hakimi-stage-star .hk-meteor,
html.hakimi-perf-mode #hakimi-stage-star .hk-bokeh-layer,
html.hakimi-perf-mode #hakimi-stage-golden .gh-meteors,
html.hakimi-perf-mode #hakimi-stage-golden .gh-fall,
html.hakimi-perf-mode #hakimi-stage-golden .gh-mote,
html.hakimi-perf-mode #hakimi-stage-golden .gh-tea-steam-group,
html.hakimi-perf-mode #hakimi-stage-golden .gh-tea-daisies {
  display: none !important;
}
html.hakimi-perf-mode #hakimi-stage-star .hk-prop,
html.hakimi-perf-mode #hakimi-stage-star .hk-pendant,
html.hakimi-perf-mode #hakimi-stage-star .hk-hourglass,
html.hakimi-perf-mode #hakimi-stage-star .hk-cat,
html.hakimi-perf-mode #hakimi-stage-star .hk-lantern,
html.hakimi-perf-mode #hakimi-stage-star .hk-hero {
  filter: none !important;
}
html.hakimi-perf-mode [data-hk-surface],
html.hakimi-perf-mode .surface-composer,
html.hakimi-perf-mode [role="menu"],
html.hakimi-perf-mode [role="listbox"],
html.hakimi-perf-mode [data-radix-popper-content-wrapper] > div,
html.hakimi-perf-mode #hakimi-theme-toggle,
html.hakimi-perf-mode #hakimi-golden-mode-toggle,
html.hakimi-perf-mode #hakimi-perf-toggle,
html.hakimi-perf-mode #hakimi-file-ctxmenu {
  backdrop-filter: none !important;
  -webkit-backdrop-filter: none !important;
}
html.hakimi-perf-mode.hakimi-skin-star [data-hk-surface="composer"] {
  background: linear-gradient(155deg, rgba(28, 26, 66, 0.96), rgba(18, 16, 46, 0.97)) !important;
  background-color: #19173c !important;
}
html.hakimi-perf-mode.hakimi-skin-star [data-hk-surface="card"] {
  background: rgba(22, 20, 52, 0.96) !important;
  background-color: rgba(22, 20, 52, 0.96) !important;
}
html.hakimi-perf-mode.hakimi-skin-star [data-hk-surface="bubble"] {
  background: rgba(44, 40, 94, 0.92) !important;
  background-color: rgba(44, 40, 94, 0.92) !important;
}
html.hakimi-perf-mode.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="composer"] {
  background: linear-gradient(155deg, rgba(38, 30, 25, 0.96), rgba(26, 20, 16, 0.97)) !important;
  background-color: #221a15 !important;
}
html.hakimi-perf-mode.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="card"] {
  background: rgba(33, 25, 20, 0.96) !important;
  background-color: rgba(33, 25, 20, 0.96) !important;
}
html.hakimi-perf-mode.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="bubble"] {
  background: rgba(60, 36, 26, 0.92) !important;
  background-color: rgba(60, 36, 26, 0.92) !important;
}
html.hakimi-perf-mode.hakimi-light-ui .surface-composer,
html.hakimi-perf-mode.hakimi-light-ui [data-hk-surface="composer"],
html.hakimi-perf-mode.hakimi-light-ui [data-hk-surface="card"],
html.hakimi-perf-mode.hakimi-light-ui [role="menu"],
html.hakimi-perf-mode.hakimi-light-ui [role="listbox"],
html.hakimi-perf-mode.hakimi-light-ui [data-radix-popper-content-wrapper] > div {
  background: var(--gh-day-card) !important;
  background-color: var(--gh-day-card) !important;
}
html.hakimi-perf-mode.hakimi-light-ui [data-hk-surface="bubble"] {
  background: var(--gh-day-hover) !important;
  background-color: var(--gh-day-hover) !important;
}

/* Star-Orbit File Context Menu & Toast (always available regardless of theme toggle) */
#hakimi-file-ctxmenu {
  position: fixed;
  z-index: 2147483647;
  min-width: 224px;
  max-width: 340px;
  padding: 6px;
  border-radius: 10px;
  background: rgba(20, 18, 48, 0.96);
  border: 1px solid rgba(236, 212, 162, 0.44);
  box-shadow:
    0 12px 34px rgba(6, 5, 20, 0.68),
    0 0 0 1px rgba(143, 139, 232, 0.18),
    inset 0 1px 0 rgba(244, 224, 186, 0.14);
  backdrop-filter: blur(16px) saturate(1.2);
  color: #f2ecff;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 12.5px;
  user-select: none;
  display: none;
}
#hakimi-file-ctxmenu.open {
  display: block;
}
#hakimi-file-ctxmenu .hk-ctx-header {
  padding: 5px 9px 7px;
  margin-bottom: 4px;
  border-bottom: 1px solid rgba(186, 174, 240, 0.16);
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
  font-size: 11px;
  color: rgba(237, 213, 162, 0.88);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
#hakimi-file-ctxmenu .hk-ctx-item {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 7px 9px;
  border: none;
  border-radius: 7px;
  background: transparent;
  color: rgba(244, 240, 255, 0.94);
  font-size: 12.5px;
  text-align: left;
  cursor: pointer;
  transition: background 0.14s ease, color 0.14s ease;
}
#hakimi-file-ctxmenu .hk-ctx-item:hover {
  background: rgba(132, 124, 228, 0.28);
  color: #fffaf0;
}
#hakimi-file-ctxmenu .hk-ctx-icon {
  width: 16px;
  text-align: center;
  opacity: 0.92;
  flex-shrink: 0;
}
#hakimi-file-toast {
  position: fixed;
  left: 50%;
  bottom: 26px;
  transform: translateX(-50%) translateY(8px);
  z-index: 2147483647;
  padding: 7px 14px;
  border-radius: 999px;
  background: rgba(22, 20, 54, 0.94);
  border: 1px solid rgba(236, 212, 162, 0.48);
  box-shadow: 0 8px 24px rgba(6, 5, 20, 0.56);
  color: #f6ead2;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  font-size: 12px;
  pointer-events: none;
  opacity: 0;
  transition: opacity 0.18s ease, transform 0.18s ease;
}
#hakimi-file-toast.show {
  opacity: 1;
  transform: translateX(-50%) translateY(0);
}

/* ==========================================================================
   Antigravity 2.38+ Holiday Frost composer fusion (原版雪花冰霜输入栏 × 双皮肤)
   原版霜花层带 -z-[1]：给承载它的卡片与我们的输入框建立独立层叠上下文，
   让冰霜稳稳画在皮肤底色之上、文字与按钮之下，并按皮肤调成同色系冰晶。
   ========================================================================== */
html.hakimi-theme-on [data-hk-surface="composer"],
html.hakimi-theme-on .surface-composer,
html.hakimi-theme-on :has(> [data-testid="holiday-frost-overlay"]) {
  isolation: isolate;
}
html.hakimi-theme-on [data-testid="holiday-frost-overlay"] {
  z-index: -1 !important;
  pointer-events: none !important;
  border-radius: inherit;
}
/* ✦ 星轨：冷白霜花微染薰衣草紫，呼应星空与香槟金边 */
html.hakimi-skin-star [data-testid="holiday-frost-overlay"] canvas {
  filter: sepia(0.22) hue-rotate(205deg) saturate(1.5) brightness(1.06);
  opacity: 0.92;
}
/* ☀ 金色黄昏 · 暖夜：烛光香槟色冰晶 */
html.hakimi-skin-golden.hakimi-golden-dark [data-testid="holiday-frost-overlay"] canvas {
  filter: sepia(0.55) saturate(1.3) brightness(1.02);
  opacity: 0.88;
}
/* 浅色皮肤（白昼 & 海盐信笺）：隐藏冬日雪花与冰霜 */
html.hakimi-light-ui [data-testid="holiday-snow-overlay"],
html.hakimi-light-ui [data-testid="holiday-frost-overlay"] {
  display: none !important;
}
#hakimi-day-petal-canvas {
  position: fixed;
  z-index: 3;
  pointer-events: none;
  display: none;
  transition: opacity 0.14s ease;
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-day-petal-canvas {
  display: block;
}
/* ⚡ 性能模式：保留原版事件驱动霜花，仅去掉调色滤镜 */
html.hakimi-perf-mode [data-testid="holiday-frost-overlay"] canvas {
  filter: none !important;
}
""" + build_golden_css() + build_seasalt_css()


def build_inject_js(assets: dict) -> bytes:
    css = build_theme_css()
    golden_art = load_golden_art()
    golden_stage_html = build_golden_stage_html(golden_art)
    seasalt_art = load_seasalt_art()
    seasalt_stage_html = build_seasalt_stage_html(seasalt_art)
    seasalt_drift_assets = build_seasalt_drift_assets()
    seasalt_composer_assets = build_seasalt_composer_assets()
    chart_svg = build_celestial_chart_svg()
    astrolabe_svg = build_astrolabe_svg_inner()

    # Live twinkling accent stars layered cleanly over the 1:1 Xiaoke backdrop
    twinkle_stars = "".join([
        f'<polygon class="hk-twinkle" style="--dur:{dur}s;--delay:{dl}s" points="{_star_points(x, y, 4, r, r*0.28)}" fill="{col}"/>'
        for x, y, r, dur, dl, col in [
            (250, 118, 7.2, 4.2, 0.2, "#edd5a2"),
            (1065, 195, 7.6, 4.8, 1.4, "#f3e6c8"),
            (1310, 165, 6.2, 5.2, 0.7, "#e896dc"),
            (375, 735, 6.5, 4.6, 1.9, "#edd5a2"),
            (945, 815, 6.8, 5.4, 0.9, "#e896dc"),
            (1485, 310, 7.2, 4.4, 1.1, "#edd5a2"),
            (90, 415, 5.8, 5.0, 2.0, "#f3e6c8"),
        ]
    ])

    bg_svg_markup = (
        '<svg class="hk-svg-bg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice">'
        f'{twinkle_stars}'
        f'{chart_svg}'
        '</svg>'
    )

    hg_ring_svg = (
        '<svg class="hk-hg-ring" viewBox="-140 -140 280 280">'
        '<g class="hk-spin-cw-mid">'
        '<circle cx="0" cy="0" r="118" fill="none" stroke="#edd5a2" stroke-opacity="0.48" stroke-width="1.2" stroke-dasharray="3.2 5.8"/>'
        '</g>'
        '<circle cx="0" cy="0" r="96" fill="none" stroke="#8f8be8" stroke-opacity="0.38" stroke-width="1.05"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.0s;--delay:0.4s" points="{_star_points(0, 106, 4, 7.0, 1.9)}" fill="#edd5a2" fill-opacity="0.95"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.2s;--delay:0.2s" points="{_star_points(-124, -34, 4, 6.2, 1.7)}" fill="#f3e6c8" fill-opacity="0.90"/>'
        f'<polygon class="hk-twinkle" style="--dur:5.0s;--delay:1.1s" points="{_star_points(118, 52, 4, 5.2, 1.4)}" fill="#f3e6c8" fill-opacity="0.86"/>'
        f'<polygon class="hk-twinkle" style="--dur:4.6s;--delay:1.8s" points="{_star_points(-82, 122, 4, 4.6, 1.3)}" fill="#edd5a2" fill-opacity="0.84"/>'
        f'<polygon class="hk-twinkle" style="--dur:5.4s;--delay:0.6s" points="{_star_points(102, -98, 4, 4.2, 1.2)}" fill="#e896dc" fill-opacity="0.84"/>'
        '</svg>'
    )

    # L4 Hero Back SVG (exact 714x828 cutout coordinate space -> 100% concentric lock at all aspect ratios!)
    # Includes Xiaoke's signature pink-violet radial aura right behind Hakimi's head!
    hero_back_svg = (
        '<svg class="hk-halo-back" viewBox="0 0 714 828" overflow="visible">'
        '<defs>'
        '  <radialGradient id="hk-hero-pink-glow" cx="50%" cy="50%" r="50%">'
        '    <stop offset="0%" stop-color="#e896dc" stop-opacity="0.58"/>'
        '    <stop offset="46%" stop-color="#e896dc" stop-opacity="0.26"/>'
        '    <stop offset="100%" stop-color="#100f25" stop-opacity="0"/>'
        '  </radialGradient>'
        '  <linearGradient id="hk-prism-orbit" x1="0%" y1="0%" x2="100%" y2="0%">'
        '    <stop offset="0%" stop-color="#96d8ee"/>'
        '    <stop offset="38%" stop-color="#8a8ee8"/>'
        '    <stop offset="72%" stop-color="#e492da"/>'
        '    <stop offset="100%" stop-color="#f2daa6"/>'
        '  </linearGradient>'
        '</defs>'
        '<circle class="hk-hero-aura" cx="380" cy="285" r="360" fill="url(#hk-hero-pink-glow)"/>'
        f'<g transform="translate(380, 285) scale(1.04)"><g class="hk-spin-ccw">{astrolabe_svg}</g></g>'
        '<g transform="translate(392, 470) rotate(-21)" class="hk-orbit-sway">'
        '  <path d="M -360 0 A 360 111 0 0 1 360 0" fill="none" stroke="url(#hk-prism-orbit)" stroke-opacity="0.68" stroke-width="3.2"/>'
        '  <path class="hk-orbit-dash" d="M -402 0 A 402 130 0 0 1 402 0" fill="none" stroke="url(#hk-prism-orbit)" stroke-opacity="0.52" stroke-width="1.9" stroke-dasharray="10 8"/>'
        '  <circle r="4.8" fill="#98e0f5" fill-opacity="0.92">'
        '    <animateMotion dur="14s" repeatCount="indefinite" path="M -360 0 A 360 111 0 0 1 360 0"/>'
        '  </circle>'
        '</g>'
        '</svg>'
    )

    hero_front_svg = (
        '<svg class="hk-halo-front" viewBox="0 0 714 828" overflow="visible">'
        '<defs>'
        '  <linearGradient id="hk-prism-front" x1="0%" y1="0%" x2="100%" y2="0%">'
        '    <stop offset="0%" stop-color="#96d8ee"/>'
        '    <stop offset="40%" stop-color="#9294ee"/>'
        '    <stop offset="72%" stop-color="#eb96de"/>'
        '    <stop offset="100%" stop-color="#f4dca8"/>'
        '  </linearGradient>'
        '</defs>'
        '<g transform="translate(392, 470) rotate(-21)" class="hk-orbit-sway">'
        '  <path d="M 360 0 A 360 111 0 0 1 -360 0" fill="none" stroke="url(#hk-prism-front)" stroke-opacity="0.95" stroke-width="3.4"/>'
        '  <path class="hk-orbit-dash" d="M 402 0 A 402 130 0 0 1 -402 0" fill="none" stroke="url(#hk-prism-front)" stroke-opacity="0.72" stroke-width="2.0" stroke-dasharray="10 8"/>'
        f'  <g><polygon points="{_star_points(0, 0, 4, 11.5, 3.0)}" fill="#fffaf0" fill-opacity="0.98"/>'
        '    <animateMotion dur="14s" repeatCount="indefinite" path="M 360 0 A 360 111 0 0 1 -360 0"/>'
        '  </g>'
        f'  <g><polygon points="{_star_points(0, 0, 4, 8.8, 2.3)}" fill="#f4dca8" fill-opacity="0.94"/>'
        '    <animateMotion dur="19s" begin="-6s" repeatCount="indefinite" path="M 402 0 A 402 130 0 0 1 -402 0"/>'
        '  </g>'
        '</g>'
        '</svg>'
    )

    bokeh_html = (
        '<div class="hk-bokeh-layer">'
        '  <div class="hk-bokeh" style="left:4.5cqw;top:40cqh;width:5.2cqh;height:5.2cqh;background:radial-gradient(circle, rgba(143,139,232,0.16) 0%, rgba(143,139,232,0.06) 42%, transparent 72%);--dur:13s;--delay:0s"></div>'
        '  <div class="hk-bokeh" style="left:62cqw;top:6cqh;width:4.8cqh;height:4.8cqh;background:radial-gradient(circle, rgba(143,139,232,0.15) 0%, rgba(143,139,232,0.05) 42%, transparent 72%);--dur:15s;--delay:2.2s"></div>'
        '  <div class="hk-bokeh" style="left:35cqw;top:92cqh;width:4.4cqh;height:4.4cqh;background:radial-gradient(circle, rgba(237,213,162,0.15) 0%, rgba(237,213,162,0.05) 42%, transparent 72%);--dur:11s;--delay:1.1s"></div>'
        '  <div class="hk-bokeh" style="right:2.5cqw;top:49cqh;width:5.8cqh;height:5.8cqh;background:radial-gradient(circle, rgba(232,150,220,0.16) 0%, rgba(232,150,220,0.06) 42%, transparent 72%);--dur:14s;--delay:3.4s"></div>'
        '  <div class="hk-bokeh" style="right:8cqw;bottom:6cqh;width:5.4cqh;height:5.4cqh;background:radial-gradient(circle, rgba(237,213,162,0.15) 0%, rgba(237,213,162,0.05) 42%, transparent 72%);--dur:12.5s;--delay:0.7s"></div>'
        '</div>'
    )

    frame_svg_markup = (
        '<svg class="hk-svg-frame" xmlns="http://www.w3.org/2000/svg">'
        '<rect x="10" y="10" width="calc(100% - 20px)" height="calc(100% - 20px)" rx="6" fill="none" stroke="#ecd4a2" stroke-opacity="0.44" stroke-width="1.2"/>'
        '<rect x="16" y="16" width="calc(100% - 32px)" height="calc(100% - 32px)" rx="4" fill="none" stroke="#ecd4a2" stroke-opacity="0.22" stroke-width="1"/>'
        '<svg x="2" y="2" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="calc(100% - 18px)" y="2" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="2" y="calc(100% - 18px)" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '<svg x="calc(100% - 18px)" y="calc(100% - 18px)" width="16" height="16" viewBox="0 0 16 16"><polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.88"/></svg>'
        '</svg>'
    )

    hg_anchor_star_svg = (
        '<svg class="hk-hg-anchor-star" viewBox="0 0 16 16">'
        '<polygon points="8,0 10,6 16,8 10,10 8,16 6,10 0,8 6,6" fill="#edd5a2" fill-opacity="0.90"/>'
        '</svg>'
    )

    file_ctx_js = r"""
  let ipcRef = null;
  try { ipcRef = require('electron').ipcRenderer; } catch (_) {}

  function normalizeLocalPath(raw) {
    if (!raw || typeof raw !== 'string') return null;
    let s = raw.trim().replace(/^["'`(<\[{]+|["'`>\]})]+$/g, '');
    if (!s) return null;
    if (/^file:\/\//i.test(s)) {
      try {
        const u = new URL(s);
        let p = decodeURIComponent(u.pathname || '');
        if (/^\/[A-Za-z]:\//.test(p)) p = p.slice(1);
        else if (u.host && /^[A-Za-z]:?$/.test(u.host)) p = u.host.replace(/:?$/, ':') + p;
        s = p;
      } catch (_) {
        s = s.replace(/^file:\/\/\/?/i, '');
        try { s = decodeURIComponent(s); } catch (__) {}
      }
    }
    // Strip hash (#L10-L20), query (?foo), and trailing :line[:col]
    s = s.split('#')[0].split('?')[0].replace(/:\d+(?::\d+)?$/, '').trim();
    if (/^[A-Za-z]:[\\/]/.test(s)) {
      return s.replace(/\//g, '\\').replace(/\\{2,}/g, '\\');
    }
    return null;
  }

  function extractPathFromString(text) {
    if (!text || typeof text !== 'string') return null;
    const t = text.trim();
    if (!t || t.length > 1024) return null;
    const direct = normalizeLocalPath(t);
    if (direct) return direct;
    const mUri = t.match(/file:\/\/\/[^\s"'<>|]+/i);
    if (mUri) {
      const p = normalizeLocalPath(mUri[0]);
      if (p) return p;
    }
    const mWin = t.match(/[A-Za-z]:[\\/][^\r\n"'<>|*?\t]+/);
    if (mWin) {
      const p = normalizeLocalPath(mWin[0].replace(/[.,;:!?)]+$/, ''));
      if (p) return p;
    }
    return null;
  }

  function extractPathFromTarget(target) {
    const attrs = ['href', 'data-path', 'data-filepath', 'data-file-path', 'data-uri', 'data-url', 'title', 'aria-label'];
    let cur = target;
    for (let depth = 0; depth < 7 && cur && cur !== document.body; depth++, cur = cur.parentElement) {
      if (cur.getAttribute) {
        for (const a of attrs) {
          const v = cur.getAttribute(a);
          const p = extractPathFromString(v);
          if (p) return p;
        }
      }
      // Best-effort inspect React props if accessible
      try {
        for (const k of Object.keys(cur)) {
          if (k.startsWith('__reactProps$')) {
            const props = cur[k];
            if (props && typeof props === 'object') {
              for (const pk of ['href', 'path', 'filePath', 'absolutePath', 'uri', 'url', 'title']) {
                const p = extractPathFromString(props[pk]);
                if (p) return p;
              }
            }
          }
        }
      } catch (_) {}
      // Inline code / chip / link text containing an explicit absolute path
      const tag = cur.tagName;
      if (tag === 'CODE' || tag === 'A' || tag === 'BUTTON' || tag === 'SPAN' || tag === 'MARK') {
        const txt = (cur.textContent || '').trim();
        if (txt.length >= 4 && txt.length <= 420 && (txt.includes(':\\') || txt.includes(':/') || /^file:\/\//i.test(txt))) {
          const p = extractPathFromString(txt);
          if (p) return p;
        }
      }
    }
    // Fallback: user selected an explicit path before right-clicking
    try {
      const sel = window.getSelection ? String(window.getSelection()).trim() : '';
      if (sel && sel.length >= 4 && sel.length <= 420) {
        const p = extractPathFromString(sel);
        if (p) return p;
      }
    } catch (_) {}
    return null;
  }

  function toFileUrl(winPath) {
    const norm = winPath.replace(/\\/g, '/').replace(/^\/+/, '');
    const parts = norm.split('/').map((seg, idx) => (idx === 0 && /^[A-Za-z]:$/.test(seg)) ? seg : encodeURIComponent(seg));
    return 'file:///' + parts.join('/');
  }

  let toastTimer = null;
  function showHkToast(msg) {
    let el = document.getElementById('hakimi-file-toast');
    if (!el) {
      el = document.createElement('div');
      el.id = 'hakimi-file-toast';
      document.body.append(el);
    }
    el.textContent = msg;
    el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 1800);
  }

  async function copyText(text) {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
        return true;
      }
    } catch (_) {}
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.cssText = 'position:fixed;left:-9999px;top:-9999px;opacity:0;';
      document.body.append(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (_) {
      return false;
    }
  }

  function setupFileContextMenu() {
    if (document.getElementById('hakimi-file-ctxmenu')) return;
    const menu = document.createElement('div');
    menu.id = 'hakimi-file-ctxmenu';
    menu.innerHTML =
      '<div class="hk-ctx-header"></div>' +
      '<button type="button" class="hk-ctx-item" data-act="reveal"><span class="hk-ctx-icon">📂</span><span>在资源管理器中显示</span></button>' +
      '<button type="button" class="hk-ctx-item" data-act="copy-path"><span class="hk-ctx-icon">📋</span><span>复制绝对路径</span></button>' +
      '<button type="button" class="hk-ctx-item" data-act="copy-name"><span class="hk-ctx-icon">📄</span><span>复制文件名</span></button>';
    document.body.append(menu);

    const headerEl = menu.querySelector('.hk-ctx-header');
    let currentPath = null;

    function closeMenu() {
      menu.classList.remove('open');
      currentPath = null;
    }

    menu.addEventListener('click', async (ev) => {
      const btn = ev.target && ev.target.closest ? ev.target.closest('.hk-ctx-item') : null;
      if (!btn || !currentPath) return;
      const act = btn.getAttribute('data-act');
      const targetPath = currentPath;
      closeMenu();
      if (act === 'reveal') {
        if (ipcRef) {
          try {
            await ipcRef.invoke('shell:reveal-in-file-picker', toFileUrl(targetPath));
            showHkToast('✦ 已在资源管理器中打开');
          } catch (err) {
            console.warn('[hakimi-file-ctx] reveal failed:', err);
            showHkToast('打开文件夹失败，已尝试复制路径');
            await copyText(targetPath);
          }
        } else {
          await copyText(targetPath);
          showHkToast('✦ 已复制路径');
        }
      } else if (act === 'copy-path') {
        const ok = await copyText(targetPath);
        showHkToast(ok ? '✦ 已复制绝对路径' : '复制失败');
      } else if (act === 'copy-name') {
        const base = targetPath.split(/[\\/]/).filter(Boolean).pop() || targetPath;
        const ok = await copyText(base);
        showHkToast(ok ? '✦ 已复制文件名：' + base : '复制失败');
      }
    });

    document.addEventListener('contextmenu', (ev) => {
      if (menu.contains(ev.target)) return;
      const filePath = extractPathFromTarget(ev.target);
      if (!filePath) {
        closeMenu();
        return;
      }
      ev.preventDefault();
      ev.stopPropagation();
      currentPath = filePath;
      const base = filePath.split(/[\\/]/).filter(Boolean).pop() || filePath;
      headerEl.textContent = base;
      headerEl.title = filePath;
      menu.classList.add('open');
      const mw = menu.offsetWidth || 236;
      const mh = menu.offsetHeight || 136;
      const x = Math.min(ev.clientX, Math.max(8, window.innerWidth - mw - 10));
      const y = Math.min(ev.clientY, Math.max(8, window.innerHeight - mh - 10));
      menu.style.left = x + 'px';
      menu.style.top = y + 'px';
    }, true);

    document.addEventListener('mousedown', (ev) => {
      if (menu.classList.contains('open') && !menu.contains(ev.target)) closeMenu();
    }, true);
    document.addEventListener('keydown', (ev) => {
      if (ev.key === 'Escape' && menu.classList.contains('open')) closeMenu();
    }, true);
    window.addEventListener('blur', closeMenu);
    window.addEventListener('scroll', closeMenu, true);
  }
"""

    js = f""";(() => {{
  if (window !== window.top || !['localhost','127.0.0.1','[::1]'].includes(location.hostname)) return;
  const THEME_STORAGE_KEY = 'hakimi_theme_mode_v6';
  const LEGACY_STORAGE_KEY = 'hakimi_star_orbit_theme_v5';
  const GOLDEN_VARIANT_KEY = 'hakimi_golden_variant_v1';
  const PERF_MODE_KEY = 'hakimi_perf_mode_v1';
  const CSS_TEXT = {json.dumps(css, ensure_ascii=False)};
  const ASSETS = {json.dumps(assets, ensure_ascii=False)};
  const BG_SVG = {json.dumps(bg_svg_markup, ensure_ascii=False)};
  const HG_RING_SVG = {json.dumps(hg_ring_svg, ensure_ascii=False)};
  const HG_ANCHOR_SVG = {json.dumps(hg_anchor_star_svg, ensure_ascii=False)};
  const HERO_BACK_SVG = {json.dumps(hero_back_svg, ensure_ascii=False)};
  const HERO_FRONT_SVG = {json.dumps(hero_front_svg, ensure_ascii=False)};
  const BOKEH_HTML = {json.dumps(bokeh_html, ensure_ascii=False)};
  const FRAME_SVG = {json.dumps(frame_svg_markup, ensure_ascii=False)};
  const GOLDEN_STAGE_HTML = {json.dumps(golden_stage_html, ensure_ascii=False)};
  const SEASALT_STAGE_HTML = {json.dumps(seasalt_stage_html, ensure_ascii=False)};
  const SEASALT_DRIFT_ASSETS = {json.dumps(seasalt_drift_assets, ensure_ascii=False)};
  const SEASALT_COMPOSER_ASSETS = {json.dumps(seasalt_composer_assets, ensure_ascii=False)};

  const SKIP_ROLES = new Set(['dialog','alertdialog','menu','menubar','listbox','tooltip','combobox']);
  const HK_OWN_IDS = new Set([
    'hakimi-theme-stage',
    'hakimi-top-chrome-bg',
    'hakimi-stage-star',
    'hakimi-stage-golden',
    'hakimi-stage-seasalt',
    'hakimi-day-petal-canvas',
    'hakimi-ss-composer-badge',
    'hakimi-ss-composer-sig',
    'hakimi-theme-controls',
    'hakimi-theme-toggle',
    'hakimi-golden-mode-toggle',
    'hakimi-perf-toggle',
    'hakimi-file-ctxmenu',
    'hakimi-file-toast',
  ]);
  let ssComposerBadgeEl = null;
  let ssComposerSigEl = null;
  let ssComposerRo = null;
  let ssComposerRoTarget = null;
  let ssStampBtnTimer = 0;
  let ssStampSigTimer = 0;
  let ssLastSendBreezeTs = 0;
  let stageEl = null;
  let topChromeBgEl = null;
  let controlsEl = null;
  let starsCanvasEl = null;
  let lastStarKey = '';
  let currentTheme = 'star';
  let currentGoldenVariant = 'dark';
  let currentPerfMode = false;
  let isWindowIdle = false;
  let isNativeLightApp = false;
  let isSyncingNativeTheme = false;
  let lastSyncedWindowHex = '';
  let nativeThemeGuardInstalled = false;
  let prebootedDaylight = false;
  const nativeIpc = (() => {{
    try {{ return require('electron').ipcRenderer; }} catch (_) {{ return null; }}
  }})();

  function readSavedThemeState() {{
    let mode = null;
    let goldenVariant = 'dark';
    try {{
      mode = localStorage.getItem(THEME_STORAGE_KEY);
      if (!mode) {{
        const legacy = localStorage.getItem(LEGACY_STORAGE_KEY);
        mode = legacy === '0' ? 'off' : 'star';
      }}
      goldenVariant = localStorage.getItem(GOLDEN_VARIANT_KEY) || 'dark';
    }} catch (_) {{
      mode = 'star';
      goldenVariant = 'dark';
    }}
    return {{
      mode: ['star', 'golden', 'seasalt', 'off'].includes(mode) ? mode : 'star',
      goldenVariant: goldenVariant === 'light' ? 'light' : 'dark',
    }};
  }}

  function pushElectronThemeSurface(hex, overlayOpts) {{
    if (!nativeIpc) return;
    if (hex && hex !== lastSyncedWindowHex) {{
      lastSyncedWindowHex = hex;
      try {{ Promise.resolve(nativeIpc.invoke('wcv:set-theme-color', hex)).catch(() => undefined); }} catch (_) {{}}
    }}
    if (overlayOpts) {{
      try {{ Promise.resolve(nativeIpc.invoke('window:set-title-bar-overlay', overlayOpts)).catch(() => undefined); }} catch (_) {{}}
    }}
  }}

  // Pre-paint anti-flash boot: apply saved Light UI (Daylight / Seasalt) BEFORE main.js paints frame 1
  function prebootAntiFlash() {{
    const saved = readSavedThemeState();
    currentTheme = saved.mode;
    currentGoldenVariant = saved.goldenVariant;
    const isGoldenDay = saved.mode === 'golden' && saved.goldenVariant === 'light';
    const isSeasalt = saved.mode === 'seasalt';
    if (!isGoldenDay && !isSeasalt) return;
    prebootedDaylight = true;
    const bootBg = isSeasalt ? '#EAF2F5' : '#F7EFE3';
    const bootInk = isSeasalt ? '#242C33' : '#2B2118';
    pushElectronThemeSurface(
      bootBg,
      isSeasalt ? {{ color: '#EAF2F5', symbolColor: '#46545F' }} : {{ color: '#F7EFE3', symbolColor: '#4E3F32' }}
    );

    const applyEarlyDom = () => {{
      const root = document.documentElement;
      if (!root) return false;
      root.classList.add('hakimi-theme-on', 'hakimi-light-ui', isSeasalt ? 'hakimi-skin-seasalt' : 'hakimi-skin-golden');
      if (isGoldenDay) root.classList.add('hakimi-golden-light');
      root.classList.remove('hakimi-skin-star', 'hakimi-golden-dark');
      if (isSeasalt) {{
        root.classList.remove('hakimi-skin-golden', 'hakimi-golden-light');
      }} else {{
        root.classList.remove('hakimi-skin-seasalt');
      }}
      root.style.colorScheme = 'light';
      root.setAttribute('data-theme', 'light');
      if (!document.getElementById('hakimi-boot-light')) {{
        const bootStyle = document.createElement('style');
        bootStyle.id = 'hakimi-boot-light';
        bootStyle.textContent = `html,body{{background:${{bootBg}}!important;color:${{bootInk}}!important;color-scheme:light!important;}}`;
        (document.head || root).appendChild(bootStyle);
      }}
      if (document.body) {{
        document.body.classList.remove('dark', 'dark-theme', 'theme-dark');
        document.body.classList.add('theme-light');
      }}
      return true;
    }};

    if (!applyEarlyDom() && typeof MutationObserver === 'function') {{
      const bootMo = new MutationObserver(() => {{
        if (applyEarlyDom() && document.body) bootMo.disconnect();
      }});
      bootMo.observe(document, {{ childList: true, subtree: true }});
    }}
  }}
  prebootAntiFlash();
  const lastStageLayout = {{ left: -1, top: -1, width: -1, height: -1, rightOpenP: -1 }};
  const layoutAnchors = {{
    sidebarEl: null,
    topChromeEl: null,
    mainChatColEl: null,
    rightPanes: [],
    dynamicRightPanes: [],
    separators: [],
  }};
  let geoTrackToken = 0;
  let lastGeoEventTs = 0;

  function mulberry32(seed) {{
    let a = seed >>> 0;
    return function() {{
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    }};
  }}

  function drawStar4(ctx, x, y, r, col, thin = 0.28) {{
    ctx.beginPath();
    for (let k = 0; k < 8; k++) {{
      const ang = (Math.PI / 2) * Math.floor(k / 2) + (k % 2 ? Math.PI / 4 : 0) - Math.PI / 2;
      const rr = (k % 2 === 0) ? r : r * thin;
      const px = x + rr * Math.cos(ang);
      const py = y + rr * Math.sin(ang);
      if (k === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }}
    ctx.closePath();
    ctx.fillStyle = col;
    ctx.fill();
  }}

  // Native HiDPI DPR renderer for Xiaoke's exact trellis + 2600 Milky-Way stars + 260 micro-stars + 22 4-pt stars + cat constellation + crescent!
  function renderCrispStarfield(stageW, stageH) {{
    if (!document.documentElement.classList.contains('hakimi-skin-star')) return;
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

    // Match SVG preserveAspectRatio="xMidYMid slice" (1600x1000 logical space -> exact native DPR pixels!)
    const W = 1600, H = 1000;
    const scale = Math.max(pw / W, ph / H);
    const offX = (pw - W * scale) * 0.5;
    const offY = (ph - H * scale) * 0.5;

    ctx.save();
    ctx.translate(offX, offY);
    ctx.scale(scale, scale);

    // 1. Feather-light 45-deg diamond trellis on offscreen canvas + radial center erase (exact Xiaoke L1!)
    const trCv = document.createElement('canvas');
    trCv.width = pw;
    trCv.height = ph;
    const tctx = trCv.getContext('2d');
    if (tctx) {{
      tctx.translate(offX, offY);
      tctx.scale(scale, scale);
      const step = 70;
      tctx.strokeStyle = 'rgba(143, 139, 232, 0.068)';
      tctx.lineWidth = 0.55 / Math.max(1, scale * 0.55);
      tctx.beginPath();
      for (let k = -H; k <= W + H; k += step) {{
        tctx.moveTo(k, 0); tctx.lineTo(k + H, H);
        tctx.moveTo(k, 0); tctx.lineTo(k - H, H);
      }}
      tctx.stroke();
      tctx.fillStyle = 'rgba(237, 213, 162, 0.13)';
      for (let i = 0; i <= Math.floor(W / step) + 1; i++) {{
        for (let j = 0; j <= Math.floor(H / step) + 1; j++) {{
          for (const [ox, oy] of [[0, 0], [step / 2, step / 2]]) {{
            tctx.beginPath();
            tctx.arc(i * step + ox, j * step + oy, 1.15, 0, Math.PI * 2);
            tctx.fill();
          }}
        }}
      }}
      // Radial center fade-out mask (clean prose zone)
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
    }}

    // 2. Full 2,600 crisp Milky-Way stardust particles (exact Xiaoke L2 distribution!)
    const rand = mulberry32(7);
    const gauss = () => {{
      const u = Math.max(1e-7, rand()), v = rand();
      return Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
    }};
    const ax = 90, ay = 70, bx = 1351, by = 503;
    const dist = Math.hypot(bx - ax, by - ay);
    const ux = (bx - ax) / dist, uy = (by - ay) / dist;
    const nx = -uy, ny = ux;
    const cols = [[243,230,200], [143,139,232], [237,213,162], [232,150,220]];
    const radii = [0.55, 0.65, 0.85, 1.05, 1.4];

    for (let i = 0; i < 2600; i++) {{
      const s = Math.pow(rand(), 0.8);
      const off = gauss() * 55 * (0.6 + 0.6 * Math.sin(s * Math.PI));
      const x = ax + ux * dist * s + nx * off;
      const y = ay + uy * dist * s + ny * off;
      if (x < 0 || x > W || y < 0 || y > H) continue;
      if (x > 430 && x < 1170 && y > 110 && y < 860 && rand() < 0.75) continue;
      const r = radii[Math.floor(rand() * radii.length)];
      const c = cols[Math.floor(rand() * cols.length)];
      const al = (60 + rand() * 140) / 255;
      ctx.fillStyle = `rgba(${{c[0]}},${{c[1]}},${{c[2]}},${{al.toFixed(3)}})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }}

    // 3. 260 scattered crisp micro-stars + 22 jewel-bright 4-point stars
    const sr = [0.65, 0.85, 1.15];
    for (let i = 0; i < 260; i++) {{
      const x = rand() * W, y = rand() * H;
      const r = sr[Math.floor(rand() * sr.length)];
      const al = (75 + rand() * 135) / 255;
      ctx.fillStyle = `rgba(243,230,200,${{al.toFixed(3)}})`;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    }}
    const starCols = ['rgba(237,213,162,0.88)', 'rgba(243,230,200,0.88)', 'rgba(232,150,220,0.86)'];
    for (let i = 0; i < 22; i++) {{
      const x = 40 + rand() * (W - 80);
      const y = 40 + rand() * (H - 80);
      const r = 4.2 + rand() * 5.0;
      drawStar4(ctx, x, y, r, starCols[Math.floor(rand() * starCols.length)], 0.28);
    }}

    // 4. Crisp cat-head constellation (shifted cleanly left of prose!)
    const ox = 195, oy = 152, csc = 0.90;
    const cat = [[0,60],[8,0],[45,38],[95,38],[132,0],[140,60],[125,110],[70,135],[15,110]].map(([x,y]) => [ox + x*csc, oy + y*csc]);
    ctx.strokeStyle = 'rgba(243,230,200,0.47)';
    ctx.lineWidth = 0.95;
    ctx.beginPath();
    cat.forEach(([x, y], idx) => idx === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y));
    ctx.closePath();
    ctx.stroke();
    for (const [x, y] of cat) drawStar4(ctx, x, y, 7.8, 'rgba(243,230,200,0.95)', 0.28);
    drawStar4(ctx, ox + 48*csc, oy + 78*csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, ox + 92*csc, oy + 78*csc, 4.2, 'rgba(237,213,162,0.92)', 0.28);

    // 5. Crisp relocated crescent moon + twin companion stars
    const mc = document.createElement('canvas');
    mc.width = 120; mc.height = 120;
    const mctx = mc.getContext('2d');
    if (mctx) {{
      mctx.fillStyle = 'rgba(243,230,200,0.88)';
      mctx.beginPath(); mctx.arc(60, 60, 22, 0, Math.PI * 2); mctx.fill();
      mctx.globalCompositeOperation = 'destination-out';
      mctx.beginPath(); mctx.arc(70, 50, 19, 0, Math.PI * 2); mctx.fill();
      ctx.drawImage(mc, 1150 - 60, 150 - 60);
    }}
    drawStar4(ctx, 1134, 124, 6.2, 'rgba(237,213,162,0.92)', 0.28);
    drawStar4(ctx, 1168, 174, 4.0, 'rgba(232,150,220,0.88)', 0.28);

    ctx.restore();
  }}

  const assetBmpCache = new Map();
  async function getAssetBitmap(key, asset) {{
    if (assetBmpCache.has(key)) return assetBmpCache.get(key);
    const prom = (async () => {{
      const bin = atob(asset.b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      return createImageBitmap(new Blob([bytes], {{ type: 'image/webp' }}));
    }})();
    assetBmpCache.set(key, prom);
    return prom;
  }}

  async function paintCutoutCanvas(canvas, key, asset) {{
    if (!canvas || !asset) return;
    canvas.width = asset.w;
    canvas.height = asset.h;
    try {{
      const bmp = await getAssetBitmap(key, asset);
      const ctx = canvas.getContext('2d');
      if (ctx) {{
        ctx.clearRect(0, 0, asset.w, asset.h);
        ctx.drawImage(bmp, 0, 0);
      }}
    }} catch (e) {{
      console.warn('[hakimi-theme] canvas paint failed:', e);
    }}
  }}

  function parseDarkOpaqueBg(bgStr) {{
    if (!bgStr || bgStr === 'transparent' || bgStr === 'rgba(0, 0, 0, 0)') return false;
    const acceptLight = isNativeLightApp || isLightUiActive();
    const m = bgStr.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (m) {{
      const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
      if (a <= 0.72) return false;
      if (r < 58 && g < 58 && b < 68 && (b - r < 14)) return true;
      if (currentTheme === 'star' && r < 48 && g < 48 && b < 80 && b >= r) return true;
      if (acceptLight && r >= 198 && g >= 202 && b >= 190 && (Math.max(r, g, b) - Math.min(r, g, b)) <= 42) return true;
      return false;
    }}
    const ms = bgStr.match(/color\\(srgb\\s+([\\d.]+)\\s+([\\d.]+)\\s+([\\d.]+)(?:\\s*\\/\\s*([\\d.]+%?))?\\)/i);
    if (ms) {{
      const aRaw = ms[4];
      const a = aRaw === undefined ? 1 : (aRaw.endsWith('%') ? parseFloat(aRaw) / 100 : parseFloat(aRaw));
      if (a <= 0.72) return false;
      const r = parseFloat(ms[1]) * 255;
      const g = parseFloat(ms[2]) * 255;
      const b = parseFloat(ms[3]) * 255;
      if (r < 58 && g < 58 && b < 68 && (b - r < 14)) return true;
      if (currentTheme === 'star' && r < 48 && g < 48 && b < 80 && b >= r) return true;
      if (acceptLight && r >= 198 && g >= 202 && b >= 190 && (Math.max(r, g, b) - Math.min(r, g, b)) <= 42) return true;
      return false;
    }}
    const mo = bgStr.match(/oklch\\(\\s*([\\d.]+%?)\\s+([\\d.]+)\\s+[\\d.]+(?:deg)?(?:\\s*\\/\\s*([\\d.]+%?))?\\s*\\)/i);
    if (mo) {{
      const aRaw = mo[3];
      const a = aRaw === undefined ? 1 : (aRaw.endsWith('%') ? parseFloat(aRaw) / 100 : parseFloat(aRaw));
      if (a <= 0.72) return false;
      const l = mo[1].endsWith('%') ? parseFloat(mo[1]) / 100 : parseFloat(mo[1]);
      const c = parseFloat(mo[2]);
      if (l < 0.34 && c < 0.055) return true;
      if (acceptLight && l > 0.84 && c < 0.045) return true;
      return false;
    }}
    const ml = bgStr.match(/oklab\\(\\s*([\\d.]+%?)\\s+(-?[\\d.]+)\\s+(-?[\\d.]+)(?:\\s*\\/\\s*([\\d.]+%?))?\\s*\\)/i);
    if (ml) {{
      const aRaw = ml[4];
      const a = aRaw === undefined ? 1 : (aRaw.endsWith('%') ? parseFloat(aRaw) / 100 : parseFloat(aRaw));
      if (a <= 0.72) return false;
      const l = ml[1].endsWith('%') ? parseFloat(ml[1]) / 100 : parseFloat(ml[1]);
      const c = Math.hypot(parseFloat(ml[2]), parseFloat(ml[3]));
      if (l < 0.34 && c < 0.055) return true;
      if (acceptLight && l > 0.84 && c < 0.045) return true;
      return false;
    }}
    return false;
  }}

  function parseOpaqueBg(bgStr) {{
    if (!bgStr || bgStr === 'transparent' || bgStr === 'rgba(0, 0, 0, 0)') return false;
    const m = bgStr.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (!m) return false;
    const a = m[4] === undefined ? 1 : +m[4];
    return a >= 0.35;
  }}

  function isDarkGradientFade(bgImg) {{
    if (!bgImg || bgImg === 'none' || !bgImg.includes('gradient')) return false;
    if (/rgb\\(\\s*[0-5]?\\d\\s*,\\s*[0-5]?\\d\\s*,\\s*[0-6]?\\d/.test(bgImg) ||
        /rgba\\(\\s*[0-5]?\\d\\s*,\\s*[0-5]?\\d\\s*,\\s*[0-6]?\\d/.test(bgImg)) {{
      return true;
    }}
    const acceptLight = isNativeLightApp || isLightUiActive();
    if (acceptLight && /rgba?\\(\\s*(?:19[89]|2[0-5]\\d)\\s*,\\s*2[0-5]\\d\\s*,\\s*(?:19\\d|2[0-5]\\d)/.test(bgImg)) {{
      return true;
    }}
    return false;
  }}

  function isInsideOverlay(el) {{
    let cur = el;
    while (cur && cur !== document.body) {{
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role && SKIP_ROLES.has(role)) return true;
      if (cur.getAttribute && cur.getAttribute('aria-modal') === 'true') return true;
      if (cur.hasAttribute && (
        cur.hasAttribute('data-radix-popper-content-wrapper') ||
        cur.hasAttribute('data-radix-portal') ||
        cur.hasAttribute('data-floating-ui-portal')
      )) return true;
      if (cur.parentElement === document.body && !HK_OWN_IDS.has(cur.id)) {{
        const pos = getComputedStyle(cur).position;
        if (pos === 'fixed') return true;
      }}
      cur = cur.parentElement;
    }}
    return false;
  }}

  function isFullscreenModal(el, vw, vh) {{
    let cur = el;
    while (cur && cur !== document.body) {{
      const role = cur.getAttribute && cur.getAttribute('role');
      if (role === 'dialog' || role === 'alertdialog' || (cur.getAttribute && cur.getAttribute('aria-modal') === 'true')) {{
        return true;
      }}
      if (cur.parentElement === document.body && !HK_OWN_IDS.has(cur.id)) {{
        const st = getComputedStyle(cur);
        if (st.position === 'fixed') {{
          const r = cur.getBoundingClientRect();
          if (r.width >= vw * 0.5 && r.height >= vh * 0.5) return true;
        }}
      }}
      cur = cur.parentElement;
    }}
    return false;
  }}

  function markAppRoot(vw, vh) {{
    if (!document.body) return;
    const kids = document.body.children;
    for (let i = 0; i < kids.length; i++) {{
      const k = kids[i];
      if (HK_OWN_IDS.has(k.id)) continue;
      const role = k.getAttribute && k.getAttribute('role');
      const isPortal = (role && SKIP_ROLES.has(role)) ||
        k.getAttribute('aria-modal') === 'true' ||
        k.hasAttribute('data-radix-portal') ||
        k.hasAttribute('data-radix-popper-content-wrapper') ||
        k.hasAttribute('data-floating-ui-portal');
      const st = getComputedStyle(k);
      if (isPortal || st.position === 'fixed' || st.position === 'absolute') {{
        if (k.hasAttribute('data-hk-app-root')) k.removeAttribute('data-hk-app-root');
        continue;
      }}
      const r = k.getBoundingClientRect();
      if (k.id === 'root' || k.id === 'app' || (r.width >= vw * 0.7 && r.height >= vh * 0.7)) {{
        if (k.getAttribute('data-hk-app-root') !== '1') k.setAttribute('data-hk-app-root', '1');
      }}
    }}
  }}

  function elementClassName(el) {{
    if (!el) return '';
    if (typeof el.className === 'string') return el.className;
    return el.className && el.className.baseVal ? el.className.baseVal : '';
  }}

  function isPanelLikeElement(el) {{
    if (!el || el.nodeType !== 1) return false;
    if (el.getAttribute && el.getAttribute('role') === 'tabpanel') return false;
    if (el.closest && el.closest('article, .prose, [class*="markdown" i], pre, code, [data-hk-surface="bubble"], [data-hk-surface="card"]')) return false;
    if (el.tagName === 'ASIDE') return true;
    if (el.hasAttribute('data-panel') || el.hasAttribute('data-panel-id')) return true;
    const surf = el.getAttribute('data-hk-surface');
    if (surf === 'pane' || surf === 'sidebar') return true;
    const cls = elementClassName(el);
    return /(?:^|[\\s_-])(sidebar|side-bar|pane|panel|drawer|inspector|subagent|right-rail|right-panel)(?:$|[\\s_-])/i.test(cls);
  }}

  function collectLayoutParents(el, maxDepth) {{
    const parents = [];
    let cur = el ? el.parentElement : null;
    let depth = 0;
    while (cur && cur !== document.body && cur !== document.documentElement && depth < maxDepth) {{
      if (!HK_OWN_IDS.has(cur.id) && !(stageEl && stageEl.contains(cur))) parents.push(cur);
      cur = cur.parentElement;
      depth++;
    }}
    return parents;
  }}

  function collectClipAncestors(el) {{
    const clips = [];
    let cur = el ? el.parentElement : null;
    let depth = 0;
    while (cur && cur !== document.body && cur !== document.documentElement && depth < 10) {{
      const st = getComputedStyle(cur);
      if (
        st.overflowX === 'hidden' || st.overflowX === 'clip' ||
        st.overflowY === 'hidden' || st.overflowY === 'clip'
      ) {{
        clips.push(cur);
      }}
      cur = cur.parentElement;
      depth++;
    }}
    return clips;
  }}

  function makeRightPaneEntry(el) {{
    return {{
      el,
      clipChain: collectClipAncestors(el),
      wrappers: collectLayoutParents(el, 2),
    }};
  }}

  function getPaneVisibleLeft(el, clipChain, vw) {{
    if (!el || !el.isConnected) return vw;
    const r = el.getBoundingClientRect();
    if (r.width < 0.5 || r.height < 0.5) return vw;
    let left = r.left;
    let right = r.right;
    let top = r.top;
    let bottom = r.bottom;
    if (clipChain) {{
      for (let i = 0; i < clipChain.length; i++) {{
        const clipEl = clipChain[i];
        if (!clipEl || !clipEl.isConnected) continue;
        const cr = clipEl.getBoundingClientRect();
        if (cr.width <= 0 || cr.height <= 0) return vw;
        if (cr.left > left) left = cr.left;
        if (cr.right < right) right = cr.right;
        if (cr.top > top) top = cr.top;
        if (cr.bottom < bottom) bottom = cr.bottom;
        if (right - left < 0.5 || bottom - top < 0.5) return vw;
      }}
    }}
    if (left >= vw - 0.5 || right <= 0) return vw;
    return left < 0 ? 0 : left;
  }}

  function resolveMainChatCol(sidebarRight, rightPaneLeft, vw, vh) {{
    const inputs = document.body ? document.body.querySelectorAll('textarea, [contenteditable="true"]') : [];
    let mainComp = null;
    let mainLeft = Infinity;
    for (let i = 0; i < inputs.length; i++) {{
      const inp = inputs[i];
      if (HK_OWN_IDS.has(inp.id) || (stageEl && stageEl.contains(inp))) continue;
      if (inp.classList && inp.classList.contains('xterm-helper-textarea')) continue;
      const ir = inp.getBoundingClientRect();
      if (ir.width < 30 || ir.height < 16) continue;
      if (ir.left < mainLeft) {{
        mainLeft = ir.left;
        mainComp = inp;
      }}
    }}
    if (!mainComp || !mainComp.isConnected) return null;
    const maxRight = rightPaneLeft < vw - 1 ? rightPaneLeft + 64 : vw;
    const maxAllowedW = sidebarRight <= 40 ? vw * 0.96 : vw * 0.90;
    let cur = mainComp;
    let best = null;
    for (let depth = 0; depth < 16 && cur && cur !== document.body && cur !== document.documentElement; depth++, cur = cur.parentElement) {{
      if (HK_OWN_IDS.has(cur.id) || (stageEl && stageEl.contains(cur))) break;
      if (cur.getAttribute && cur.getAttribute('data-hk-app-root') === '1') break;
      const r = cur.getBoundingClientRect();
      if (r.width > maxAllowedW) break;
      if (r.height >= vh * 0.45 && r.width >= 240 && r.left >= sidebarRight - 24 && r.right <= maxRight + 64) {{
        best = cur;
      }}
    }}
    return best;
  }}

  const LAYOUT_TRANSITION_PROPS = new Set([
    'width', 'min-width', 'max-width', 'flex-basis', 'left', 'right',
    'transform', 'translate', 'margin-left', 'margin-right', 'grid-template-columns',
  ]);

  function hasLayoutTransition(st) {{
    if (!st) return false;
    const propRaw = st.transitionProperty || '';
    if (!propRaw || propRaw === 'none') return false;
    const durRaw = st.transitionDuration || '';
    if (!durRaw || durRaw === '0s') return false;
    const props = propRaw.split(',');
    const durs = durRaw.split(',');
    for (let i = 0; i < durs.length; i++) {{
      const dur = parseFloat(durs[i]);
      if (!Number.isFinite(dur) || dur <= 0.02) continue;
      const p = (props[i % props.length] || '').trim().toLowerCase();
      if (!p || p === 'all' || LAYOUT_TRANSITION_PROPS.has(p)) return true;
    }}
    return false;
  }}

  function hasLayoutAnimation(st) {{
    if (!st) return false;
    const nameRaw = st.animationName || '';
    if (!nameRaw || nameRaw === 'none') return false;
    const durRaw = st.animationDuration || '';
    if (!durRaw || durRaw === '0s') return false;
    const durs = durRaw.split(',');
    for (let i = 0; i < durs.length; i++) {{
      const v = parseFloat(durs[i]);
      if (Number.isFinite(v) && v > 0.02) return true;
    }}
    return false;
  }}

  function hasLayoutMotion(st) {{
    return hasLayoutTransition(st) || hasLayoutAnimation(st);
  }}

  function computeRightOpenProgress(vw, rightPaneLeft) {{
    if (rightPaneLeft >= vw - 1) return 0;
    const openW = Math.max(0, vw - rightPaneLeft);
    const refW = Math.min(460, Math.max(260, vw * 0.22));
    return Math.round(Math.min(1, openW / refW) * 1000) / 1000;
  }}

  function isLargeLayoutMutationTarget(el, vh) {{
    if (!el || el.nodeType !== 1) return false;
    if (el.closest && el.closest('article, .prose, [class*="markdown" i], pre, code')) return false;
    const r = el.getBoundingClientRect();
    if (r.height >= vh * 0.35 && r.width >= 80) return true;
    const vw = window.innerWidth || 1920;
    if (r.height >= vh * 0.35 && r.right >= vw - 36 && r.left >= vw * 0.25) return true;
    if (isPanelLikeElement(el) && r.height >= vh * 0.18) return true;
    if (r.height >= vh * 0.30 && r.width >= 40) {{
      let p = el.parentElement;
      for (let depth = 0; depth < 2 && p; depth++, p = p.parentElement) {{
        if (isPanelLikeElement(p)) return true;
      }}
    }}
    return false;
  }}

  function isLayoutSizedTransitionTarget(el, vh) {{
    if (!el || el.nodeType !== 1) return false;
    if (el.closest && el.closest('article, .prose, [class*="markdown" i], pre, code')) return false;
    const r = el.getBoundingClientRect();
    if (r.height >= vh * 0.30 || r.width >= 120) return true;
    const vw = window.innerWidth || 1920;
    if (r.height >= vh * 0.35 && r.right >= vw - 36 && r.left >= vw * 0.25) return true;
    return isPanelLikeElement(el) && (r.height >= vh * 0.18 || r.width >= 160);
  }}

  function hasDockedRightEmbed(el, vw, vh, minLeft) {{
    if (!el || !el.querySelectorAll) return false;
    const embeds = el.querySelectorAll('iframe, webview');
    if (!embeds.length) return false;
    for (let i = 0; i < embeds.length; i++) {{
      const emb = embeds[i];
      if (!emb.isConnected) continue;
      if (emb.closest && emb.closest('[data-hk-surface="bubble"], [data-hk-surface="card"], article, .prose, [class*="markdown" i]')) continue;
      const ir = emb.getBoundingClientRect();
      if (ir.width >= 180 && ir.height >= vh * 0.48 && ir.right >= vw - 48 && ir.left >= minLeft) {{
        return true;
      }}
    }}
    return false;
  }}

  function isNativeBrowserPunchThrough(el, st, vw, vh, minLeft) {{
    if (!el || el.nodeType !== 1) return false;
    const bgStr = st ? st.backgroundColor : getComputedStyle(el).backgroundColor;
    if (parseDarkOpaqueBg(bgStr)) return false;
    if (hasDockedRightEmbed(el, vw, vh, minLeft)) return false;
    if (el.querySelectorAll) {{
      const urlInputs = el.querySelectorAll('input[type="url"], input[placeholder*="http" i], input[placeholder*="URL" i], input[placeholder*="Search or enter" i]');
      for (let i = 0; i < urlInputs.length; i++) {{
        const u = urlInputs[i];
        const ur = u.getBoundingClientRect();
        const ust = getComputedStyle(u);
        if (ur.width >= 80 && ur.height >= 18 && ust.display !== 'none' && ust.visibility !== 'hidden') {{
          return true;
        }}
      }}
      const wcvNodes = el.querySelectorAll('[data-wcv], [class*="browser-view" i], [class*="webcontents" i]');
      for (let i = 0; i < wcvNodes.length; i++) {{
        const w = wcvNodes[i];
        const wr = w.getBoundingClientRect();
        const wst = getComputedStyle(w);
        if (wr.width >= 180 && wr.height >= 160 && wst.display !== 'none' && wst.visibility !== 'hidden') {{
          return true;
        }}
      }}
    }}
    const textLen = (el.innerText || '').trim().length;
    const hasPanelUi = Boolean(el.querySelector && el.querySelector(
      'button, a, [role="menuitem"], [role="treeitem"], [role="tab"], .monaco-editor, .xterm, [data-hk-surface="card"]'
    ));
    return textLen < 16 && !hasPanelUi;
  }}

  function getActiveComposerRect() {{
    const c = typeof findActiveComposerEl === 'function' ? findActiveComposerEl() : null;
    if (!c || !c.isConnected) return null;
    const r = c.getBoundingClientRect();
    return (r.width >= 200 && r.height >= 40) ? r : null;
  }}

  function isRightPaneCandidate(el, vw, vh) {{
    if (!el || !el.isConnected) return false;
    if (el.getAttribute && el.getAttribute('role') === 'tabpanel') return false;
    if (el.closest && el.closest('article, .prose, [class*="markdown" i], pre, code')) return false;
    const sb = layoutAnchors.sidebarEl;
    if (sb && (el === sb || sb.contains(el))) return false;
    const mc = layoutAnchors.mainChatColEl;
    if (mc && (el === mc || el.contains(mc) || mc.contains(el))) return false;
    const surf = el.getAttribute('data-hk-surface');
    if (surf === 'stage' || surf === 'sidebar' || surf === 'chrome' || surf === 'composer' || surf === 'bubble' || surf === 'card') return false;
    const panelLike = isPanelLikeElement(el);
    if (!panelLike && el.querySelector && el.querySelector('[data-hk-surface="composer"], [data-hk-surface="bubble"], [data-hk-surface="card"], textarea:not(.xterm-helper-textarea)')) return false;
    const r = el.getBoundingClientRect();
    if (r.height < vh * 0.35) return false;
    if (r.right < vw - 36) return false;
    const compR = getActiveComposerRect();
    if (compR && r.left < compR.right - 24) return false;
    const sbRight = (sb && sb.isConnected) ? Math.round(sb.getBoundingClientRect().right) : (lastStageLayout.left > 0 ? lastStageLayout.left : 0);
    const minRightLeft = Math.max(vw * 0.28, sbRight + 220);
    if (r.left < minRightLeft) return false;
    if (r.width < 80) {{
      return r.right >= vw - 36 && (panelLike || hasLayoutMotion(getComputedStyle(el)) || (el.parentElement && hasLayoutMotion(getComputedStyle(el.parentElement))));
    }}
    return panelLike || surf === 'pane' || hasDockedRightEmbed(el, vw, vh, minRightLeft) || (r.right >= vw - 36 && r.width <= vw * 0.62);
  }}

  function registerGeometryCandidate(el) {{
    if (!el || el.nodeType !== 1 || !document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) return;
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;
    if (!isRightPaneCandidate(el, vw, vh)) return;
    const list = layoutAnchors.dynamicRightPanes;
    for (let i = 0; i < list.length; i++) {{
      if (list[i].el === el) {{
        list[i].clipChain = collectClipAncestors(el);
        return;
      }}
    }}
    if (list.length >= 3) list.shift();
    list.push(makeRightPaneEntry(el));
  }}

  function discoverSlidingRightPaneFromChatCol(vw, vh) {{
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return false;
    if (layoutAnchors.rightPanes.length > 0 || layoutAnchors.dynamicRightPanes.length > 0) return false;
    const sbEl = layoutAnchors.sidebarEl;
    const chatCol = layoutAnchors.mainChatColEl;
    if (!chatCol || !chatCol.isConnected || !chatCol.parentElement) return false;
    const seen = new Set();
    const candidates = [];
    const pushCand = (el) => {{
      if (!el || el.nodeType !== 1 || !el.isConnected || seen.has(el)) return;
      if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) return;
      if (sbEl && (el === sbEl || sbEl.contains(el))) return;
      if (el === chatCol || el.contains(chatCol) || chatCol.contains(el)) return;
      if (el.getAttribute && el.getAttribute('role') === 'tabpanel') return;
      if (el.closest && el.closest('article, .prose, [class*="markdown" i], pre, code')) return;
      const surf = el.getAttribute && el.getAttribute('data-hk-surface');
      if (surf === 'stage' || surf === 'sidebar' || surf === 'chrome' || surf === 'composer' || surf === 'bubble' || surf === 'card') return;
      if (el.querySelector && el.querySelector('[data-hk-surface="composer"], [data-hk-surface="bubble"], [data-hk-surface="card"], textarea:not(.xterm-helper-textarea)')) return;
      seen.add(el);
      candidates.push(el);
    }};
    const kids = chatCol.parentElement.children;
    for (let i = 0; i < kids.length; i++) pushCand(kids[i]);
    if (chatCol.parentElement.parentElement && chatCol.parentElement.parentElement !== document.body) {{
      const gkids = chatCol.parentElement.parentElement.children;
      for (let i = 0; i < gkids.length; i++) pushCand(gkids[i]);
    }}
    let found = false;
    const compR = getActiveComposerRect();
    const sbRight = (sbEl && sbEl.isConnected) ? Math.round(sbEl.getBoundingClientRect().right) : (lastStageLayout.left > 0 ? lastStageLayout.left : 0);
    const minRightLeft = Math.max(vw * 0.25, sbRight + 220);
    for (let i = 0; i < candidates.length; i++) {{
      const c = candidates[i];
      const r = c.getBoundingClientRect();
      if (compR && r.left < compR.right - 24) continue;
      if (r.height >= vh * 0.35 && r.right >= vw - 36 && r.left >= minRightLeft) {{
        const list = layoutAnchors.dynamicRightPanes;
        if (!list.some((item) => item.el === c)) {{
          if (list.length >= 3) list.shift();
          list.push(makeRightPaneEntry(c));
        }}
        found = true;
      }}
    }}
    return found;
  }}

  function syncControlsPosition() {{
    if (!controlsEl || !document.body) return;
    const vw = window.innerWidth || 1920;

    let stageTop = 48;
    const topChromeEl = layoutAnchors.topChromeEl;
    if (topChromeEl && topChromeEl.isConnected) {{
      const tr = topChromeEl.getBoundingClientRect();
      if (tr.height >= 20 && tr.bottom <= 90) stageTop = Math.round(tr.bottom);
    }}

    let sidebarRight = 0;
    const sidebarEl = layoutAnchors.sidebarEl;
    if (sidebarEl && sidebarEl.isConnected) {{
      const sr = sidebarEl.getBoundingClientRect();
      if (sr.width >= 1 && sr.height >= 1) sidebarRight = Math.max(0, Math.round(sr.right));
    }}

    const maxBarBottom = Math.min(76, Math.max(58, stageTop + 10));
    const minLeft = Math.max(sidebarRight + 24, vw * 0.36);
    const items = [];
    const cands = document.body.querySelectorAll('button, a, [role="button"]');
    for (let i = 0; i < cands.length; i++) {{
      const el = cands[i];
      if (HK_OWN_IDS.has(el.id)) continue;
      if (stageEl && stageEl.contains(el)) continue;
      if (controlsEl.contains(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.width < 16 || r.width > 260 || r.height < 16 || r.height > 44) continue;
      if (r.top < 0 || r.bottom > maxBarBottom) continue;
      if (r.left < minLeft) continue;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.05) continue;
      items.push({{ left: r.left, right: r.right, cy: r.top + r.height / 2 }});
    }}

    items.sort((a, b) => b.right - a.right);
    let foundCluster = false;
    let clusterLeft = vw;
    const clusterCenters = [];
    for (let i = 0; i < items.length; i++) {{
      const it = items[i];
      if (!foundCluster) {{
        if (vw - it.right <= 200) {{
          foundCluster = true;
          clusterLeft = it.left;
          clusterCenters.push(it.cy);
        }}
      }} else if (clusterLeft - it.right <= 96) {{
        clusterLeft = Math.min(clusterLeft, it.left);
        clusterCenters.push(it.cy);
      }} else {{
        break;
      }}
    }}

    const rawRight = foundCluster ? Math.round(vw - clusterLeft + 12) : 152;
    const ctrlW = Math.round(controlsEl.getBoundingClientRect().width) || 190;
    const maxRight = Math.max(12, vw - sidebarRight - ctrlW - 16);
    const nextRight = Math.max(12, Math.min(rawRight, maxRight)) + 'px';

    const ctrlH = Math.round(controlsEl.getBoundingClientRect().height) || 24;
    let centerY;
    if (clusterCenters.length > 0) {{
      clusterCenters.sort((a, b) => a - b);
      const mid = Math.floor(clusterCenters.length / 2);
      centerY = clusterCenters.length % 2 === 1
        ? clusterCenters[mid]
        : (clusterCenters[mid - 1] + clusterCenters[mid]) / 2;
    }} else {{
      centerY = stageTop / 2;
    }}
    const nextTop = Math.max(4, Math.round(centerY - ctrlH / 2)) + 'px';

    if (controlsEl.style.right !== nextRight) controlsEl.style.right = nextRight;
    if (controlsEl.style.top !== nextTop) controlsEl.style.top = nextTop;
  }}

  function syncStageGeometry(runStarfield) {{
    syncControlsPosition();
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return false;
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;

    let stageLeft = 0;
    const sidebarEl = layoutAnchors.sidebarEl;
    if (sidebarEl && sidebarEl.isConnected) {{
      const sr = sidebarEl.getBoundingClientRect();
      if (sr.width >= 1 && sr.height >= 1) stageLeft = Math.max(0, Math.round(sr.right));
      else layoutAnchors.sidebarEl = null;
    }}

    let stageTop = 34;
    const topChromeEl = layoutAnchors.topChromeEl;
    if (topChromeEl && topChromeEl.isConnected) {{
      const tr = topChromeEl.getBoundingClientRect();
      if (tr.height >= 20 && tr.bottom <= 90) stageTop = Math.max(24, Math.round(tr.bottom));
    }} else if (document.body) {{
      let maxBtnBottom = 0;
      const tbBtns = document.body.querySelectorAll('button, a, [role="button"]');
      for (let i = 0; i < tbBtns.length; i++) {{
        const el = tbBtns[i];
        if (HK_OWN_IDS.has(el.id)) continue;
        if (stageEl && stageEl.contains(el)) continue;
        if (controlsEl && controlsEl.contains(el)) continue;
        const r = el.getBoundingClientRect();
        if (r.width >= 16 && r.width <= 260 && r.height >= 16 && r.height <= 44 && r.top >= 0 && r.bottom <= 60 && r.right >= vw - 220) {{
          if (r.bottom > maxBtnBottom) maxBtnBottom = r.bottom;
        }}
      }}
      if (maxBtnBottom > 0) {{
        stageTop = Math.max(34, Math.min(56, Math.round(maxBtnBottom + 11)));
      }}
    }}
    if (topChromeBgEl) {{
      const nextBgH = stageTop + 'px';
      if (topChromeBgEl.style.height !== nextBgH) topChromeBgEl.style.height = nextBgH;
    }}

    const compR = getActiveComposerRect();
    let rightPaneLeft = vw;
    const roots = layoutAnchors.rightPanes;
    for (let i = 0; i < roots.length; i++) {{
      const entry = roots[i];
      if (!entry || !entry.el || !entry.el.isConnected) continue;
      if (entry.el.getBoundingClientRect().right < vw - 36) continue;
      const left = getPaneVisibleLeft(entry.el, entry.clipChain, vw);
      if (compR && left < compR.right - 24) continue;
      if (left < rightPaneLeft) rightPaneLeft = left;
    }}
    const dynamicRoots = layoutAnchors.dynamicRightPanes;
    let dynWrite = 0;
    for (let i = 0; i < dynamicRoots.length; i++) {{
      const entry = dynamicRoots[i];
      if (!entry || !entry.el || !entry.el.isConnected) continue;
      if (entry.el.getBoundingClientRect().right < vw - 36) continue;
      const left = getPaneVisibleLeft(entry.el, entry.clipChain, vw);
      if (compR && left < compR.right - 24) continue;
      dynamicRoots[dynWrite++] = entry;
      if (left < rightPaneLeft) rightPaneLeft = left;
    }}
    dynamicRoots.length = dynWrite;

    const seps = layoutAnchors.separators;
    for (let i = 0; i < seps.length; i++) {{
      const sep = seps[i];
      if (!sep || !sep.isConnected) continue;
      const sr = sep.getBoundingClientRect();
      if (compR && sr.left < compR.right - 24) continue;
      if (sr.width >= 1 && sr.width <= 20 && sr.height >= vh * 0.40 && sr.left < rightPaneLeft) {{
        rightPaneLeft = sr.left;
      }}
    }}
    rightPaneLeft = Math.min(vw, Math.max(0, Math.round(rightPaneLeft)));

    const stageW = Math.max(300, rightPaneLeft - stageLeft);
    const stageH = Math.max(300, vh - stageTop);
    const rightOpen = rightPaneLeft < vw - 1;
    const rightOpenP = computeRightOpenProgress(vw, rightPaneLeft);
    const changed = (
      stageLeft !== lastStageLayout.left ||
      stageTop !== lastStageLayout.top ||
      stageW !== lastStageLayout.width ||
      stageH !== lastStageLayout.height ||
      rightOpenP !== lastStageLayout.rightOpenP
    );
    if (changed) {{
      stageEl.style.left = stageLeft + 'px';
      stageEl.style.top = stageTop + 'px';
      stageEl.style.width = stageW + 'px';
      stageEl.style.height = stageH + 'px';
      stageEl.style.setProperty('--hk-right-open-p', String(rightOpenP));
      stageEl.setAttribute('data-hk-right-open', rightOpen ? '1' : '0');
      lastStageLayout.left = stageLeft;
      lastStageLayout.top = stageTop;
      lastStageLayout.width = stageW;
      lastStageLayout.height = stageH;
      lastStageLayout.rightOpenP = rightOpenP;
    }}
    if (runStarfield) {{
      renderCrispStarfield(stageW, stageH);
      syncDayPetalOverlay();
    }} else {{
      syncDayPetalBounds();
    }}
    syncSeasaltComposerDecor();
    return changed;
  }}

  function startGeometryTrack(durationMs) {{
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    if (typeof requestAnimationFrame !== 'function') {{
      syncStageGeometry(true);
      scheduleScan();
      return;
    }}
    const token = ++geoTrackToken;
    const startedAt = performance.now();
    const duration = Math.min(600, Math.max(120, Number(durationMs) || 520));
    const deadline = startedAt + duration;
    let stableFrames = 0;
    let lastKey = '';
    const step = () => {{
      if (token !== geoTrackToken) return;
      syncStageGeometry(false);
      const key = lastStageLayout.left + ':' + lastStageLayout.top + ':' + lastStageLayout.width + ':' + lastStageLayout.height + ':' + lastStageLayout.rightOpenP;
      if (key === lastKey) stableFrames++;
      else {{
        stableFrames = 0;
        lastKey = key;
      }}
      const now = performance.now();
      if (now >= deadline || (stableFrames >= 8 && now - startedAt >= 200)) {{
        syncStageGeometry(true);
        scheduleScan();
        return;
      }}
      requestAnimationFrame(step);
    }};
    requestAnimationFrame(step);
  }}

  let layoutRO = null;
  let roTargets = new Set();
  function parseRgbAlpha(str) {{
    if (!str || str === 'transparent' || str === 'rgba(0, 0, 0, 0)') return null;
    const m = str.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (!m) return null;
    const r = +m[1], g = +m[2], b = +m[3], a = m[4] === undefined ? 1 : +m[4];
    const lum = 0.299 * r + 0.587 * g + 0.114 * b;
    return {{ r, g, b, a, lum }};
  }}

  function clearDayButtonContrast() {{
    const tagged = document.querySelectorAll('[data-hk-cta-fg]');
    for (let i = 0; i < tagged.length; i++) {{
      tagged[i].removeAttribute('data-hk-cta-fg');
    }}
  }}

  function isLightUiActive() {{
    return currentTheme === 'seasalt' || (currentTheme === 'golden' && currentGoldenVariant === 'light');
  }}

  function hasContrastIssue(el, fg, checkDarkText) {{
    if (fg && (fg.a === undefined || fg.a >= 0.35)) {{
      if (checkDarkText ? fg.lum < 185 : fg.lum >= 215) return true;
    }}
    const children = el.querySelectorAll('span, p, div, strong, em, svg');
    const limit = Math.min(children.length, 16);
    for (let i = 0; i < limit; i++) {{
      const ch = children[i];
      if (!ch || (ch.tagName !== 'SVG' && !ch.textContent)) continue;
      const cfg = parseRgbAlpha(getComputedStyle(ch).color);
      if (cfg && (cfg.a === undefined || cfg.a >= 0.35)) {{
        if (checkDarkText ? cfg.lum < 185 : cfg.lum >= 215) return true;
      }}
    }}
    return false;
  }}

  function syncDayButtonContrast() {{
    if (!isLightUiActive()) {{
      clearDayButtonContrast();
      return;
    }}
    if (!document.body) return;
    const btns = document.body.querySelectorAll('a, button, [role="button"]');
    for (let i = 0; i < btns.length; i++) {{
      const el = btns[i];
      if (HK_OWN_IDS.has(el.id) || (stageEl && stageEl.contains(el)) || (controlsEl && controlsEl.contains(el))) continue;
      const cs = getComputedStyle(el);
      const bg = parseRgbAlpha(cs.backgroundColor);
      const fg = parseRgbAlpha(cs.color);
      const curAttr = el.getAttribute('data-hk-cta-fg');
      if (bg && bg.a >= 0.80 && bg.lum < 158) {{
        if (curAttr === 'dark') el.removeAttribute('data-hk-cta-fg');
        if (hasContrastIssue(el, fg, true)) {{
          if (curAttr !== 'light') el.setAttribute('data-hk-cta-fg', 'light');
        }}
      }} else if (bg && bg.a >= 0.80 && bg.lum >= 200) {{
        if (curAttr === 'light') el.removeAttribute('data-hk-cta-fg');
        if (hasContrastIssue(el, fg, false)) {{
          if (curAttr !== 'dark') el.setAttribute('data-hk-cta-fg', 'dark');
        }}
      }} else if (curAttr && (!bg || bg.a < 0.80 || (curAttr === 'light' && bg.lum >= 175) || (curAttr === 'dark' && bg.lum < 185))) {{
        el.removeAttribute('data-hk-cta-fg');
      }}
    }}
  }}

  function syncLayoutObserver(targets) {{
    if (typeof ResizeObserver !== 'function') return;
    if (!layoutRO) {{
      layoutRO = new ResizeObserver((entries) => {{
        let dirty = false;
        for (let i = 0; i < entries.length; i++) {{
          const ent = entries[i];
          const target = ent.target;
          if (!target || !target.isConnected) continue;
          const rect = target.getBoundingClientRect();
          const w = Math.round(rect.width);
          const l = Math.round(rect.left);
          const prevW = target.__hkLastW;
          const prevL = target.__hkLastL;
          target.__hkLastW = w;
          target.__hkLastL = l;
          if (prevW !== undefined && (Math.abs(w - prevW) >= 1 || Math.abs(l - prevL) >= 1)) {{
            dirty = true;
          }}
        }}
        if (dirty) {{
          discoverSlidingRightPaneFromChatCol(window.innerWidth || 1920, window.innerHeight || 1080);
          syncStageGeometry(false);
          startGeometryTrack(520);
          scheduleScan();
        }}
      }});
    }}
    const nextSet = new Set(targets.filter(Boolean));
    roTargets.forEach((el) => {{
      if (!nextSet.has(el)) {{
        try {{ layoutRO.unobserve(el); }} catch (_) {{}}
      }}
    }});
    nextSet.forEach((el) => {{
      if (!roTargets.has(el)) {{
        const rect = el.getBoundingClientRect();
        el.__hkLastW = Math.round(rect.width);
        el.__hkLastL = Math.round(rect.left);
        try {{ layoutRO.observe(el); }} catch (_) {{}}
      }}
    }});
    roTargets = nextSet;
  }}

  function scanAndLayout() {{
    syncControlsPosition();
    if (!document.documentElement.classList.contains('hakimi-theme-on') || !stageEl) return;
    const isLightUi = document.documentElement.classList.contains('hakimi-light-ui');
    const vw = window.innerWidth || 1920;
    const vh = window.innerHeight || 1080;
    markAppRoot(vw, vh);

    let sidebarRight = 0;
    let topChromeBottom = 34;
    let rightPaneLeft = vw;
    let sidebarEl = null;
    let topChromeEl = null;
    const rightPaneEls = [];
    const separatorEls = [];

    const preMainChatCol = resolveMainChatCol(0, vw, vw, vh);
    const compR = getActiveComposerRect();
    const nodes = document.body ? document.body.querySelectorAll('div, main, section, aside, nav, header, footer, article, button, form') : [];
    const maxSidebarWidth = Math.min(vw * 0.48, Math.max(540, vw * 0.45));
    let detectedSidebarRight = (layoutAnchors.sidebarEl && layoutAnchors.sidebarEl.isConnected)
      ? Math.max(0, Math.round(layoutAnchors.sidebarEl.getBoundingClientRect().right))
      : 0;
    for (let i = 0; i < nodes.length; i++) {{
      const el = nodes[i];
      if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (isFullscreenModal(el, vw, vh)) continue;
      const rect = el.getBoundingClientRect();
      if (
        rect.left <= 16 &&
        rect.width >= 160 &&
        rect.width <= maxSidebarWidth &&
        rect.height >= vh * 0.58 &&
        rect.right < vw - 140 &&
        !el.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea)')
      ) {{
        if (el.getAttribute('data-hk-surface') === 'sidebar' || el.tagName === 'ASIDE' || el.tagName === 'NAV' || parseDarkOpaqueBg(getComputedStyle(el).backgroundColor)) {{
          detectedSidebarRight = Math.max(detectedSidebarRight, Math.round(rect.right));
        }}
      }}
    }}
    for (let i = 0; i < nodes.length; i++) {{
      const el = nodes[i];
      if (HK_OWN_IDS.has(el.id) || stageEl.contains(el)) continue;
      if (isFullscreenModal(el, vw, vh)) {{
        if (el.hasAttribute('data-hk-surface')) el.removeAttribute('data-hk-surface');
        continue;
      }}
      const rect = el.getBoundingClientRect();
      if (rect.width < 18 || rect.height < 8) continue;

      const curSurf = el.getAttribute('data-hk-surface');
      const st = getComputedStyle(el);

      if (
        rect.left <= 16 &&
        rect.width >= 160 &&
        rect.width <= maxSidebarWidth &&
        rect.height >= vh * 0.58 &&
        rect.right < vw - 140 &&
        !el.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea)')
      ) {{
        const isSidebarLike = (curSurf === 'sidebar') || el.tagName === 'ASIDE' || el.tagName === 'NAV' || parseDarkOpaqueBg(st.backgroundColor);
        if (isSidebarLike) {{
          if (curSurf !== 'sidebar') el.setAttribute('data-hk-surface', 'sidebar');
          sidebarRight = Math.max(sidebarRight, Math.round(rect.right));
          sidebarEl = el;
          continue;
        }}
      }}

      const effSideRight = sidebarRight > 0 ? sidebarRight : detectedSidebarRight;
      const isMainTopBar = (
        el.tagName !== 'BUTTON' &&
        el.tagName !== 'A' &&
        (
          (rect.left <= 30 && rect.width >= vw * 0.72) ||
          (effSideRight > 0 && rect.left >= effSideRight - 8 && rect.left <= effSideRight + 28 && rect.right >= vw - 24 && rect.width >= (vw - effSideRight) * 0.55)
        )
      );
      if (
        rect.top <= 4 &&
        rect.height >= 24 &&
        rect.height <= 64 &&
        (isMainTopBar || (rect.width >= 72 && (rect.left <= 30 || rect.right >= vw - 24)))
      ) {{
        if (curSurf === 'chrome' || isMainTopBar || parseDarkOpaqueBg(st.backgroundColor) || (isLightUi && parseOpaqueBg(st.backgroundColor))) {{
          if (curSurf !== 'chrome') el.setAttribute('data-hk-surface', 'chrome');
          if (Math.round(rect.bottom) >= topChromeBottom) {{
            topChromeBottom = Math.round(rect.bottom);
            topChromeEl = el;
          }}
          continue;
        }}
      }}

      const minRightLeft = Math.max(vw * 0.25, sidebarRight + 220);
      const hasChatContent = Boolean(el.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea), [data-hk-surface="bubble"]'));
      const inMainChat = Boolean(preMainChatCol && (el === preMainChatCol || el.contains(preMainChatCol) || preMainChatCol.contains(el)));
      const overlapsComposer = Boolean(compR && rect.left < compR.right - 24);
      const inChatCardOrMd = Boolean(el.closest && el.closest('article, .prose, [class*="markdown" i], [role="tabpanel"]'));
      if (curSurf === 'pane' && (hasChatContent || inMainChat || overlapsComposer || inChatCardOrMd || rect.right < vw - 36)) {{
        el.removeAttribute('data-hk-surface');
      }}
      const dockedEmbed = !hasChatContent && !inMainChat && !overlapsComposer && !inChatCardOrMd && rect.right >= vw - 36 && hasDockedRightEmbed(el, vw, vh, minRightLeft);
      if (
        !hasChatContent &&
        !inMainChat &&
        !overlapsComposer &&
        !inChatCardOrMd &&
        curSurf !== 'bubble' &&
        curSurf !== 'card' &&
        curSurf !== 'composer' &&
        curSurf !== 'sidebar' &&
        rect.left >= minRightLeft &&
        rect.right >= vw - 36 &&
        (sidebarRight === 0 || rect.left > sidebarRight + 40) &&
        rect.height >= vh * 0.45 &&
        rect.width >= 180 &&
        rect.width <= vw * 0.72
      ) {{
        const isWcvBrowser = isNativeBrowserPunchThrough(el, st, vw, vh, minRightLeft);
        if (isWcvBrowser) {{
          if (curSurf === 'pane') el.removeAttribute('data-hk-surface');
        }} else if (dockedEmbed || curSurf === 'pane' || el.tagName === 'ASIDE' || el.hasAttribute('data-panel') || el.hasAttribute('data-panel-id') || parseDarkOpaqueBg(st.backgroundColor) || !isWcvBrowser) {{
          if (curSurf !== 'pane') el.setAttribute('data-hk-surface', 'pane');
        }}
        if (!rightPaneEls.some((p) => p === el || p.contains(el))) {{
          rightPaneEls.push(el);
        }}
        continue;
      }}

      if (isInsideOverlay(el)) {{
        if (parseDarkOpaqueBg(st.backgroundColor) && rect.width >= 100 && rect.height >= 28) {{
          if (curSurf !== 'card') el.setAttribute('data-hk-surface', 'card');
        }}
        continue;
      }}

      if (rect.width >= vw * 0.18 && rect.height <= 160 && isDarkGradientFade(st.backgroundImage)) {{
        if (curSurf !== 'fade') el.setAttribute('data-hk-surface', 'fade');
        continue;
      }}

      const isActualCtrlBtn = el.tagName === 'BUTTON' || el.getAttribute('role') === 'button' || rect.width <= 52;
      const isTopRightWinBtnLight = isLightUi && rect.top <= 12 && rect.bottom <= 42 && rect.right >= vw - 180 && rect.width <= 60 && parseOpaqueBg(st.backgroundColor);
      if (isActualCtrlBtn && ((rect.top <= 72 && rect.height <= 46 && rect.width <= 180 && parseDarkOpaqueBg(st.backgroundColor)) || isTopRightWinBtnLight)) {{
        if (curSurf !== 'chrome-btn') el.setAttribute('data-hk-surface', 'chrome-btn');
        continue;
      }}

      if (!parseDarkOpaqueBg(st.backgroundColor)) continue;
      if (sidebarEl && sidebarEl.contains(el)) continue;

      if (rect.top <= 90 && rect.height >= 22 && rect.height <= 64 && (parseFloat(st.borderRadius) <= 4 || rect.width >= vw * 0.55) && (rect.width >= 160 || (rect.width >= 96 && rect.right >= vw - 24))) {{
        if (curSurf !== 'chrome') el.setAttribute('data-hk-surface', 'chrome');
        continue;
      }}

      if (rect.height >= 32 && rect.height <= 260 && rect.width >= 44 && rect.width <= 960 && parseFloat(st.borderRadius) >= 8) {{
        if (!el.querySelector('textarea, [contenteditable="true"], iframe, webview')) {{
          if (rect.width <= 460 && parseFloat(st.borderRadius) >= 14 && rect.height <= 120) {{
            if (curSurf !== 'bubble') el.setAttribute('data-hk-surface', 'bubble');
          }} else {{
            if (curSurf !== 'card') el.setAttribute('data-hk-surface', 'card');
          }}
          continue;
        }}
      }}

      if (rect.height >= vh * 0.45 && rect.width >= 260) {{
        if (curSurf !== 'stage') el.setAttribute('data-hk-surface', 'stage');
      }}
    }}

    const inputs = document.body ? document.body.querySelectorAll('textarea, [contenteditable="true"]') : [];
    for (let i = 0; i < inputs.length; i++) {{
      let cur = inputs[i].parentElement;
      for (let depth = 0; depth < 6 && cur && cur !== document.body; depth++, cur = cur.parentElement) {{
        const cr = cur.getBoundingClientRect();
        const cst = getComputedStyle(cur);
        const hasBorder = parseFloat(cst.borderTopWidth) > 0 || parseFloat(cst.borderRadius) >= 10;
        if (hasBorder && cr.height >= 48 && cr.height <= 360 && cr.width >= 220 && cr.width <= 960 && cr.bottom > vh * 0.55) {{
          if (cur.getAttribute('data-hk-surface') !== 'composer') cur.setAttribute('data-hk-surface', 'composer');
          break;
        }}
      }}
    }}

    if (sidebarEl) {{
      const sNodes = sidebarEl.querySelectorAll('div, button, a, li, section, header');
      for (let i = 0; i < sNodes.length; i++) {{
        const se = sNodes[i];
        const sr = se.getBoundingClientRect();
        if (sr.height < 18 || sr.height > 72 || sr.width < 40) continue;
        const sst = getComputedStyle(se);
        const rad = parseFloat(sst.borderRadius) || 0;
        const hasBorder = parseFloat(sst.borderTopWidth) > 0 && sst.borderTopColor !== 'rgba(0, 0, 0, 0)';
        const bgM = sst.backgroundColor && sst.backgroundColor.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
        const bgAlpha = bgM ? (bgM[4] === undefined ? 1 : +bgM[4]) : 0;
        const isNeutralBg = bgM && bgAlpha > 0.04 && Math.abs(+bgM[3] - +bgM[1]) < (isLightUi ? 36 : 16);
        const isActiveHint = se.getAttribute('aria-selected') === 'true' || se.getAttribute('aria-current') === 'page' || (rad >= 6 && hasBorder && isNeutralBg);
        if (isActiveHint) {{
          if (se.getAttribute('data-hk-surface') !== 'sidebar-active') se.setAttribute('data-hk-surface', 'sidebar-active');
        }} else if (parseDarkOpaqueBg(sst.backgroundColor)) {{
          if (se.getAttribute('data-hk-surface') !== 'sidebar-row') se.setAttribute('data-hk-surface', 'sidebar-row');
        }}
      }}
    }}

    const minSepLeft = Math.max(vw * 0.25, sidebarRight + 220);
    const sepNodes = document.body
      ? document.body.querySelectorAll('[data-panel-resize-handle-id], [role="separator"], [data-resize-handle], [class*="resize-handle" i], [class*="resizer" i]')
      : [];
    for (let i = 0; i < sepNodes.length; i++) {{
      const sep = sepNodes[i];
      if (HK_OWN_IDS.has(sep.id) || stageEl.contains(sep)) continue;
      const sr = sep.getBoundingClientRect();
      if (sr.left <= sidebarRight + 40) continue;
      if (compR && sr.left < compR.right - 24) continue;
      if (sr.height >= vh * 0.40 && sr.width >= 1 && sr.width <= 20 && sr.left >= minSepLeft && sr.right < vw - 160) {{
        separatorEls.push(sep);
        rightPaneLeft = Math.min(rightPaneLeft, Math.round(sr.left));
        const nextSib = sep.nextElementSibling;
        if (nextSib && !HK_OWN_IDS.has(nextSib.id) && !stageEl.contains(nextSib)) {{
          const nr = nextSib.getBoundingClientRect();
          const nst = getComputedStyle(nextSib);
          if (
            nst.display !== 'none' &&
            nst.visibility !== 'hidden' &&
            nr.left >= minSepLeft &&
            nr.right >= vw - 36 &&
            nr.height >= vh * 0.45 &&
            nr.width >= 160 &&
            nr.width <= vw * 0.72 &&
            !nextSib.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea), [data-hk-surface="bubble"]') &&
            !rightPaneEls.some((p) => p === nextSib || p.contains(nextSib))
          ) {{
            rightPaneEls.push(nextSib);
          }}
        }}
      }}
    }}

    if (preMainChatCol && preMainChatCol.isConnected) {{
      let cur = preMainChatCol;
      for (let depth = 0; depth < 3 && cur && cur !== document.body && cur.parentElement && cur.parentElement !== document.body; depth++, cur = cur.parentElement) {{
        const cr = cur.getBoundingClientRect();
        if (cr.left <= sidebarRight + 48 && cr.right < vw - 160 && cr.height >= vh * 0.45) {{
          const sibs = cur.parentElement.children;
          let foundSplitPane = false;
          for (let i = 0; i < sibs.length; i++) {{
            const sib = sibs[i];
            if (!sib || sib === cur || HK_OWN_IDS.has(sib.id) || stageEl.contains(sib)) continue;
            const sr = sib.getBoundingClientRect();
            if (
              sr.left >= minSepLeft &&
              sr.left >= cr.right - 8 &&
              (!compR || sr.left >= compR.right - 24) &&
              sr.right >= vw - 24 &&
              sr.height >= vh * 0.45 &&
              sr.width >= 180 &&
              sr.width <= vw * 0.72 &&
              !sib.querySelector('[data-hk-surface="composer"], textarea:not(.xterm-helper-textarea), [data-hk-surface="bubble"]')
            ) {{
              if (!rightPaneEls.some((p) => p === sib || p.contains(sib))) {{
                rightPaneEls.push(sib);
              }}
              const sibSt = getComputedStyle(sib);
              const sibIsWcv = isNativeBrowserPunchThrough(sib, sibSt, vw, vh, minSepLeft);
              if (sibIsWcv) {{
                if (sib.getAttribute('data-hk-surface') === 'pane') sib.removeAttribute('data-hk-surface');
              }} else {{
                const ss = sib.getAttribute('data-hk-surface');
                if (!ss || ss === 'pane' || ss === 'stage') {{
                  if (ss !== 'pane') sib.setAttribute('data-hk-surface', 'pane');
                }}
              }}
              foundSplitPane = true;
            }}
          }}
          if (foundSplitPane) break;
        }}
      }}
    }}

    const rightPaneRoots = rightPaneEls
      .filter((el) => !rightPaneEls.some((other) => other !== el && other.contains(el)))
      .map((el) => makeRightPaneEntry(el));
    for (let i = 0; i < rightPaneRoots.length; i++) {{
      const entry = rightPaneRoots[i];
      const left = getPaneVisibleLeft(entry.el, entry.clipChain, vw);
      if (left < rightPaneLeft) rightPaneLeft = left;
      const paneSt = getComputedStyle(entry.el);
      if (!isNativeBrowserPunchThrough(entry.el, paneSt, vw, vh, 0)) {{
        const ps = entry.el.getAttribute('data-hk-surface');
        if (!ps || ps === 'pane' || ps === 'stage') {{
          if (ps !== 'pane') entry.el.setAttribute('data-hk-surface', 'pane');
        }}
        const pr = entry.el.getBoundingClientRect();
        const children = entry.el.querySelectorAll('div, header, section, aside, nav');
        for (let j = 0; j < children.length; j++) {{
          const child = children[j];
          if (HK_OWN_IDS.has(child.id) || stageEl.contains(child) || child.tagName === 'BUTTON') continue;
          const cs = child.getAttribute('data-hk-surface');
          if (cs === 'card' || cs === 'bubble' || cs === 'composer' || cs === 'sidebar') continue;
          const cr = child.getBoundingClientRect();
          if (cr.width < 140 || cr.height < 24) continue;
          const cst = getComputedStyle(child);
          if (!parseDarkOpaqueBg(cst.backgroundColor)) continue;
          if (parseFloat(cst.borderRadius) >= 8 && cr.width < pr.width * 0.96 && cr.height < vh * 0.80) continue;
          if (cr.top <= 90 && cr.height >= 24 && cr.height <= 56 && (cr.width >= pr.width * 0.70 || cr.right >= vw - 24)) {{
            if (cs !== 'chrome') child.setAttribute('data-hk-surface', 'chrome');
          }} else if (cr.width >= pr.width * 0.75 || cr.height >= vh * 0.35) {{
            if (cs !== 'pane') child.setAttribute('data-hk-surface', 'pane');
          }}
        }}
      }}
    }}

    layoutAnchors.sidebarEl = sidebarEl;
    layoutAnchors.topChromeEl = topChromeEl;
    layoutAnchors.mainChatColEl = resolveMainChatCol(sidebarRight, rightPaneLeft, vw, vh);
    layoutAnchors.rightPanes = rightPaneRoots;
    layoutAnchors.separators = separatorEls;

    const dyn = layoutAnchors.dynamicRightPanes;
    let dynWrite = 0;
    for (let i = 0; i < dyn.length; i++) {{
      const de = dyn[i];
      if (!de || !de.el || !de.el.isConnected) continue;
      if (sidebarRight > 0 && de.el.getBoundingClientRect().left <= sidebarRight + 40) continue;
      if (!isRightPaneCandidate(de.el, vw, vh)) continue;
      if (rightPaneRoots.some((r) => r.el === de.el)) continue;
      de.clipChain = collectClipAncestors(de.el);
      de.wrappers = collectLayoutParents(de.el, 2);
      dyn[dynWrite++] = de;
    }}
    dyn.length = dynWrite;

    const observedTargets = [sidebarEl, layoutAnchors.mainChatColEl, ...separatorEls];
    for (let i = 0; i < rightPaneRoots.length; i++) {{
      observedTargets.push(rightPaneRoots[i].el, ...rightPaneRoots[i].wrappers);
    }}
    for (let i = 0; i < dyn.length; i++) {{
      observedTargets.push(dyn[i].el, ...dyn[i].wrappers);
    }}
    syncLayoutObserver(observedTargets);
    syncDayButtonContrast();
    syncComposerSendBtn(findActiveComposerEl());
    syncStageGeometry(true);
  }}

  let scanTimer = null;
  function scheduleScan() {{
    if (scanTimer) return;
    scanTimer = setTimeout(() => {{
      scanTimer = null;
      requestAnimationFrame(scanAndLayout);
    }}, 150);
  }}

  const THEME_ORDER = ['star', 'golden', 'seasalt', 'off'];
  const THEME_LABELS = {{
    star: '✦ 星轨皮肤',
    golden: '☀ 金色黄昏',
    seasalt: '🌊 海盐信笺',
    off: '✧ 原版',
  }};

  function detectNativeLightApp() {{
    if (prebootedDaylight) return false;
    try {{
      if (document.body && document.body.classList.contains('theme-light') && !document.body.classList.contains('dark')) {{
        return true;
      }}
      const bg = getComputedStyle(document.body).backgroundColor || '';
      const m = bg.match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)/);
      if (m) {{
        const lum = 0.299 * (+m[1]) + 0.587 * (+m[2]) + 0.114 * (+m[3]);
        return lum > 180;
      }}
    }} catch (_) {{}}
    return false;
  }}

  function syncNativeTheme(mode, goldenVariant) {{
    if (isSyncingNativeTheme) return;
    isSyncingNativeTheme = true;
    try {{
      const root = document.documentElement;
      const body = document.body;
      const wantLight = mode === 'seasalt' || (mode === 'golden' && goldenVariant === 'light') || (mode === 'off' && isNativeLightApp);
      const bootEl = document.getElementById('hakimi-boot-light');
      if (!wantLight && bootEl) bootEl.remove();

      if (root) {{
        const scheme = wantLight ? 'light' : 'dark';
        if (root.style.colorScheme !== scheme) root.style.colorScheme = scheme;
        if (root.getAttribute('data-theme') !== scheme) root.setAttribute('data-theme', scheme);
      }}
      if (body) {{
        if (wantLight) {{
          body.classList.remove('dark', 'dark-theme', 'theme-dark');
          body.classList.add('theme-light');
        }} else {{
          body.classList.remove('theme-light');
          body.classList.add('dark', 'dark-theme', 'theme-dark');
        }}
      }}

      if (mode === 'seasalt') {{
        pushElectronThemeSurface('#EAF2F5', {{ color: '#EAF2F5', symbolColor: '#46545F' }});
      }} else if (mode === 'golden' && goldenVariant === 'light') {{
        pushElectronThemeSurface('#F7EFE3', {{ color: '#F7EFE3', symbolColor: '#4E3F32' }});
      }} else if (mode === 'golden') {{
        pushElectronThemeSurface('#1D1613', {{ color: '#1C1511', symbolColor: '#F4EBE1' }});
      }} else if (mode === 'star') {{
        pushElectronThemeSurface('#100F25', {{ color: '#13122B', symbolColor: '#F4E4C6' }});
      }} else {{
        pushElectronThemeSurface(
          wantLight ? '#FFFFFF' : '#070708',
          wantLight ? {{ color: '#FAFAFA', symbolColor: '#0A0A0C' }} : {{ color: '#131313', symbolColor: '#FAFAFA' }}
        );
      }}
    }} finally {{
      isSyncingNativeTheme = false;
    }}
  }}

  function installNativeThemeGuard() {{
    if (nativeThemeGuardInstalled || typeof MutationObserver !== 'function') return;
    nativeThemeGuardInstalled = true;
    const enforceIfDaylight = () => {{
      if (isSyncingNativeTheme) return;
      if (!(currentTheme === 'seasalt' || (currentTheme === 'golden' && currentGoldenVariant === 'light'))) return;
      const root = document.documentElement;
      const body = document.body;
      const needsFix = (
        (root && (root.style.colorScheme !== 'light' || root.getAttribute('data-theme') !== 'light')) ||
        (body && (
          body.classList.contains('dark') ||
          body.classList.contains('dark-theme') ||
          body.classList.contains('theme-dark') ||
          !body.classList.contains('theme-light')
        ))
      );
      if (needsFix) syncNativeTheme(currentTheme, currentGoldenVariant);
    }};
    const guardMo = new MutationObserver(enforceIfDaylight);
    if (document.documentElement) {{
      guardMo.observe(document.documentElement, {{ attributes: true, attributeFilter: ['style', 'data-theme'] }});
    }}
    if (document.body) {{
      guardMo.observe(document.body, {{ attributes: true, attributeFilter: ['class'] }});
    }}
  }}

  function readSavedPerfMode() {{
    try {{
      return localStorage.getItem(PERF_MODE_KEY) === '1';
    }} catch (_) {{
      return false;
    }}
  }}

  function syncSvgSmilAnimations() {{
    if (!stageEl) return;
    const pauseAll = currentPerfMode || currentTheme === 'off' || isWindowIdle;
    const svgs = stageEl.querySelectorAll('svg');
    for (let i = 0; i < svgs.length; i++) {{
      const svg = svgs[i];
      try {{
        if (pauseAll) {{
          if (typeof svg.pauseAnimations === 'function') svg.pauseAnimations();
        }} else {{
          if (typeof svg.unpauseAnimations === 'function') svg.unpauseAnimations();
        }}
      }} catch (_) {{}}
    }}
  }}

  function syncWindowIdleState() {{
    const nextIdle = Boolean(document.hidden) || (typeof document.hasFocus === 'function' && !document.hasFocus());
    if (nextIdle === isWindowIdle) return;
    isWindowIdle = nextIdle;
    document.documentElement.classList.toggle('hakimi-window-idle', isWindowIdle);
    syncSvgSmilAnimations();
    syncDayPetalOverlay();
    syncSeasaltDandelionDrift();
    syncSeasaltComposerDecor();
  }}

  /* ==========================================================================
     Golden Hour Daylight Composer Daisy & Petal Drift Engine (🌤 白昼专属落花)
     Drifting white daisies & warm petals that settle organically along the
     composer's rounded top edge, puff gently on typing/sending, freeze into a
     static flower rim in Performance Mode / Reduced Motion, and pause on blur.
     ========================================================================== */
  let dayPetalCanvas = null;
  let dayPetalCtx = null;
  let dayPetalRaf = 0;
  let dayPetalLastTs = 0;
  let dayPetalDrawTs = 0;
  let dayPetalLastPuffTs = 0;
  let dayPetalW = 0;
  let dayPetalH = 148;
  let dayPetalCompW = 0;
  let dayPetalCompR = 20;
  let dayPetalFalling = [];
  let dayPetalSettled = [];
  let dayPetalPuffs = [];
  const DAY_PETAL_OVERFLOW_X = 20;
  const DAY_PETAL_TOP_PAD = 114;
  const DAY_PETAL_COLORS = ['#f08a4b', '#f5a96b', '#e8b44c', '#f9dec4', '#e37742'];
  const dayPetalReducedMq = typeof window.matchMedia === 'function'
    ? window.matchMedia('(prefers-reduced-motion: reduce)')
    : null;

  function isDayPetalThemeActive() {{
    return currentTheme === 'golden' && currentGoldenVariant === 'light';
  }}

  function isDayPetalStaticOnly() {{
    return currentPerfMode || Boolean(dayPetalReducedMq && dayPetalReducedMq.matches);
  }}

  function dayPetalRimY(localX) {{
    // Match composer's rounded top corners (top edge sits at y = DAY_PETAL_TOP_PAD)
    const x0 = DAY_PETAL_OVERFLOW_X;
    const cw = dayPetalCompW;
    const r = Math.min(dayPetalCompR, cw * 0.25, 28);
    const dx = localX - x0;
    if (dx < 0 || dx > cw) return DAY_PETAL_TOP_PAD + 14;
    if (dx < r) {{
      const u = r - dx;
      return DAY_PETAL_TOP_PAD + (r - Math.sqrt(Math.max(0, r * r - u * u)));
    }}
    if (dx > cw - r) {{
      const u = dx - (cw - r);
      return DAY_PETAL_TOP_PAD + (r - Math.sqrt(Math.max(0, r * r - u * u)));
    }}
    return DAY_PETAL_TOP_PAD;
  }}

  function drawTinyDaisy(ctx, x, y, r, rot, alpha) {{
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.globalAlpha = alpha;
    const n = 7;
    ctx.fillStyle = '#fffdf8';
    ctx.strokeStyle = 'rgba(186, 134, 72, 0.42)';
    ctx.lineWidth = 0.65;
    for (let i = 0; i < n; i++) {{
      const a = (i / n) * Math.PI * 2;
      ctx.save();
      ctx.rotate(a);
      ctx.beginPath();
      ctx.ellipse(r * 0.62, 0, r * 0.56, r * 0.29, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }}
    ctx.beginPath();
    ctx.arc(0, 0, r * 0.38, 0, Math.PI * 2);
    ctx.fillStyle = '#e0773e';
    ctx.fill();
    ctx.beginPath();
    ctx.arc(-r * 0.1, -r * 0.1, r * 0.16, 0, Math.PI * 2);
    ctx.fillStyle = '#f8c35c';
    ctx.fill();
    ctx.restore();
  }}

  function drawWarmPetal(ctx, x, y, rx, ry, rot, col, alpha) {{
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.globalAlpha = alpha;
    ctx.beginPath();
    ctx.moveTo(-rx, 0);
    ctx.bezierCurveTo(-rx * 0.45, -ry * 1.15, rx * 0.65, -ry * 0.95, rx, 0);
    ctx.bezierCurveTo(rx * 0.55, ry * 0.95, -rx * 0.45, ry * 1.05, -rx, 0);
    ctx.closePath();
    ctx.fillStyle = col;
    ctx.fill();
    ctx.strokeStyle = 'rgba(176, 108, 48, 0.28)';
    ctx.lineWidth = 0.55;
    ctx.stroke();
    ctx.restore();
  }}

  function drawTinyLeaf(ctx, x, y, rx, ry, rot, alpha) {{
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.globalAlpha = alpha;
    ctx.beginPath();
    ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    ctx.fillStyle = '#8fa86a';
    ctx.fill();
    ctx.restore();
  }}

  function seedDayPetalLayout(compW) {{
    const rand = mulberry32(20261205);
    dayPetalSettled = [];
    dayPetalFalling = [];
    dayPetalPuffs = [];
    const xMin = DAY_PETAL_OVERFLOW_X + 16;
    const xMax = DAY_PETAL_OVERFLOW_X + Math.max(40, compW - 16);
    const span = Math.max(40, xMax - xMin);

    // 1. Organic scattered petals along composer top edge (slightly fuller near ends, airy in center)
    const petalCount = Math.min(44, Math.max(20, Math.round(compW / 18)));
    for (let i = 0; i < petalCount; i++) {{
      let t = (i + 0.15 + rand() * 0.7) / petalCount;
      // Gently bias slightly toward shoulders so it feels wind-drifted along corners
      if (rand() < 0.35) t = t < 0.5 ? t * 0.68 : 1 - (1 - t) * 0.68;
      const x = xMin + t * span;
      const rim = dayPetalRimY(x);
      dayPetalSettled.push({{
        kind: rand() < 0.10 ? 'leaf' : 'petal',
        x,
        y: rim - 0.6 - rand() * 2.8,
        rx: 3.1 + rand() * 2.2,
        ry: 1.7 + rand() * 1.2,
        rot: (rand() - 0.5) * 1.4,
        col: DAY_PETAL_COLORS[Math.floor(rand() * DAY_PETAL_COLORS.length)],
        alpha: 0.82 + rand() * 0.16,
        grow: 1,
      }});
    }}

    // 2. Dainty resting little daisies perched naturally along the top rim
    const daisyCount = Math.min(10, Math.max(5, Math.round(compW / 86)));
    for (let i = 0; i < daisyCount; i++) {{
      const t = (i + 0.25 + rand() * 0.5) / daisyCount;
      const x = xMin + 8 + t * Math.max(20, span - 16);
      const rim = dayPetalRimY(x);
      dayPetalSettled.push({{
        kind: 'daisy',
        x,
        y: rim - 2.4 - rand() * 2.2,
        r: 4.4 + rand() * 2.0,
        rot: rand() * Math.PI * 2,
        alpha: 0.94,
        grow: 1,
      }});
    }}

    // 3. Drifting sky petals & occasional tiny daisies
    const skyCount = Math.min(20, Math.max(12, Math.round(compW / 44)));
    for (let i = 0; i < skyCount; i++) {{
      const isDaisy = i % 5 === 0;
      dayPetalFalling.push({{
        kind: isDaisy ? 'daisy' : 'petal',
        x: DAY_PETAL_OVERFLOW_X + rand() * compW,
        y: rand() * (DAY_PETAL_TOP_PAD - 8),
        vy: isDaisy ? (14 + rand() * 9) : (16 + rand() * 14),
        vx: -4 - rand() * 8,
        swayAmp: 7 + rand() * 10,
        swayFreq: 0.9 + rand() * 1.1,
        phase: rand() * Math.PI * 2,
        rot: rand() * Math.PI * 2,
        vrot: (rand() - 0.5) * 1.8,
        r: isDaisy ? (4.0 + rand() * 1.6) : (3.2 + rand() * 2.0),
        ry: 1.7 + rand() * 1.1,
        col: DAY_PETAL_COLORS[Math.floor(rand() * DAY_PETAL_COLORS.length)],
        alpha: isDaisy ? 0.92 : (0.76 + rand() * 0.20),
      }});
    }}
  }}

  function findActiveComposerEl() {{
    const cands = document.querySelectorAll('[data-hk-surface="composer"], .surface-composer');
    let best = null;
    let bestBottom = -1;
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    for (let i = 0; i < cands.length; i++) {{
      const el = cands[i];
      if (!el.isConnected || isFullscreenModal(el, vw, vh)) continue;
      const r = el.getBoundingClientRect();
      if (r.width < 220 || r.height < 40 || r.bottom <= 40 || r.top >= vh) continue;
      if (r.bottom > bestBottom) {{
        bestBottom = r.bottom;
        best = el;
      }}
    }}
    return best;
  }}

  function isDayPetalOccluded(comp, r) {{
    const vw = window.innerWidth || 1440;
    const vh = window.innerHeight || 900;
    const modals = document.querySelectorAll('[role="dialog"], [role="alertdialog"], [aria-modal="true"]');
    for (let i = 0; i < modals.length; i++) {{
      const m = modals[i];
      if (!m.isConnected || HK_OWN_IDS.has(m.id)) continue;
      const mr = m.getBoundingClientRect();
      if (mr.width < 200 || mr.height < 140) continue;
      const mst = getComputedStyle(m);
      if (mst.display === 'none' || mst.visibility === 'hidden' || parseFloat(mst.opacity) < 0.05) continue;
      return true;
    }}
    if (typeof document.elementFromPoint === 'function') {{
      const y = Math.max(2, Math.min(vh - 2, Math.round(r.top + 6)));
      const xs = [r.left + r.width * 0.25, r.left + r.width * 0.5, r.left + r.width * 0.75];
      for (let i = 0; i < xs.length; i++) {{
        const x = Math.max(2, Math.min(vw - 2, Math.round(xs[i])));
        const hit = document.elementFromPoint(x, y);
        if (!hit || hit === comp || comp.contains(hit)) continue;
        if (isFullscreenModal(hit, vw, vh) || isInsideOverlay(hit)) return true;
      }}
    }}
    return false;
  }}

  function syncDayPetalBounds() {{
    if (!dayPetalCanvas || !isDayPetalThemeActive()) return false;
    const comp = findActiveComposerEl();
    if (!comp) {{
      dayPetalCanvas.style.opacity = '0';
      return false;
    }}
    const r = comp.getBoundingClientRect();
    if (isDayPetalOccluded(comp, r)) {{
      dayPetalCanvas.style.opacity = '0';
      return false;
    }}
    const cw = Math.round(r.width);
    const left = Math.round(r.left - DAY_PETAL_OVERFLOW_X);
    const top = Math.round(r.top - DAY_PETAL_TOP_PAD);
    const totalW = cw + DAY_PETAL_OVERFLOW_X * 2;
    const rad = parseFloat(getComputedStyle(comp).borderTopLeftRadius) || 20;
    dayPetalCompR = Math.max(8, Math.min(28, rad));

    dayPetalCanvas.style.opacity = '1';
    dayPetalCanvas.style.left = left + 'px';
    dayPetalCanvas.style.top = top + 'px';
    dayPetalCanvas.style.width = totalW + 'px';
    dayPetalCanvas.style.height = dayPetalH + 'px';

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (Math.abs(cw - dayPetalCompW) >= 4 || dayPetalW !== totalW) {{
      dayPetalCompW = cw;
      dayPetalW = totalW;
      dayPetalCanvas.width = Math.round(totalW * dpr);
      dayPetalCanvas.height = Math.round(dayPetalH * dpr);
      dayPetalCtx = dayPetalCanvas.getContext('2d');
      if (dayPetalCtx) dayPetalCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
      seedDayPetalLayout(cw);
    }}
    return true;
  }}

  function puffDayPetals(count) {{
    if (!isDayPetalThemeActive() || isDayPetalStaticOnly() || isWindowIdle || !dayPetalCompW) return;
    const now = performance.now();
    if (count < 6 && now - dayPetalLastPuffTs < 110) return;
    dayPetalLastPuffTs = now;
    const xMin = DAY_PETAL_OVERFLOW_X + 20;
    const span = Math.max(30, dayPetalCompW - 40);
    for (let i = 0; i < count; i++) {{
      if (dayPetalPuffs.length >= 26) break;
      const x = xMin + Math.random() * span;
      const y = dayPetalRimY(x) - 2;
      const isDaisy = count >= 6 && i === 0;
      dayPetalPuffs.push({{
        kind: isDaisy ? 'daisy' : 'petal',
        x,
        y,
        vx: (Math.random() - 0.52) * 58,
        vy: -(24 + Math.random() * 34),
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 4.2,
        r: isDaisy ? 4.6 : (3.0 + Math.random() * 2.0),
        ry: 1.7 + Math.random() * 1.0,
        col: DAY_PETAL_COLORS[Math.floor(Math.random() * DAY_PETAL_COLORS.length)],
        life: 0,
        max: 0.85 + Math.random() * 0.65,
      }});
    }}
    // Slightly rustle a few settled petals
    if (count >= 6 && dayPetalSettled.length > 0) {{
      for (let i = 0; i < dayPetalSettled.length; i++) {{
        if (Math.random() < 0.28) dayPetalSettled[i].grow = 0.25;
      }}
    }}
  }}

  function renderDayPetalsFrame(tSec, dt, staticOnly) {{
    if (!dayPetalCtx || !dayPetalW) return;
    const ctx = dayPetalCtx;
    ctx.clearRect(0, 0, dayPetalW, dayPetalH);

    // 1. Draw settled fallen petals & little daisies perched along composer top rim
    for (let i = 0; i < dayPetalSettled.length; i++) {{
      const s = dayPetalSettled[i];
      if (!staticOnly && s.grow < 1) {{
        s.grow = Math.min(1, s.grow + dt * 0.35);
      }}
      const a = s.alpha * (staticOnly ? 1 : s.grow);
      if (a <= 0.02) continue;
      if (s.kind === 'daisy') {{
        drawTinyDaisy(ctx, s.x, s.y, s.r * (0.7 + 0.3 * (staticOnly ? 1 : s.grow)), s.rot, a);
      }} else if (s.kind === 'leaf') {{
        drawTinyLeaf(ctx, s.x, s.y, s.rx, s.ry, s.rot, a * 0.85);
      }} else {{
        drawWarmPetal(ctx, s.x, s.y, s.rx, s.ry, s.rot, s.col, a);
      }}
    }}

    if (staticOnly) return;

    // 2. Step & draw falling sky daisies and petals
    for (let i = 0; i < dayPetalFalling.length; i++) {{
      const f = dayPetalFalling[i];
      if (dt > 0) {{
        f.y += f.vy * dt;
        f.x += (f.vx + Math.sin(tSec * f.swayFreq + f.phase) * f.swayAmp) * dt;
        f.rot += f.vrot * dt;
      }}
      const rim = dayPetalRimY(f.x);
      if (f.y >= rim - 1 || f.x < 4 || f.x > dayPetalW - 4) {{
        // Reset gracefully at top sky
        f.x = DAY_PETAL_OVERFLOW_X + Math.random() * dayPetalCompW;
        f.y = -6 - Math.random() * 14;
        continue;
      }}
      const fadeIn = Math.min(1, Math.max(0, (f.y + 4) / 22));
      const fadeOut = f.y > rim - 12 ? Math.max(0.25, (rim - f.y) / 12) : 1;
      const a = f.alpha * fadeIn * fadeOut;
      if (f.kind === 'daisy') {{
        drawTinyDaisy(ctx, f.x, f.y, f.r, f.rot, a);
      }} else {{
        drawWarmPetal(ctx, f.x, f.y, f.r, f.ry, f.rot, f.col, a);
      }}
    }}

    // 3. Step & draw interactive breeze-puffed petals
    for (let i = dayPetalPuffs.length - 1; i >= 0; i--) {{
      const p = dayPetalPuffs[i];
      p.life += dt;
      if (p.life >= p.max) {{
        dayPetalPuffs.splice(i, 1);
        continue;
      }}
      p.vy += 42 * dt;
      p.vx *= (1 - 0.55 * dt);
      p.x += p.vx * dt;
      p.y += p.vy * dt;
      p.rot += p.vrot * dt;
      const a = Math.max(0, 1 - p.life / p.max) * 0.92;
      if (p.kind === 'daisy') {{
        drawTinyDaisy(ctx, p.x, p.y, p.r, p.rot, a);
      }} else {{
        drawWarmPetal(ctx, p.x, p.y, p.r, p.ry, p.rot, p.col, a);
      }}
    }}
  }}

  function stopDayPetalLoop() {{
    if (dayPetalRaf) {{
      cancelAnimationFrame(dayPetalRaf);
      dayPetalRaf = 0;
    }}
    dayPetalLastTs = 0;
    dayPetalDrawTs = 0;
  }}

  function dayPetalLoop(ts) {{
    dayPetalRaf = 0;
    if (!isDayPetalThemeActive() || isWindowIdle || isDayPetalStaticOnly()) return;
    if (dayPetalDrawTs === 0 || ts - dayPetalDrawTs >= 33 || dayPetalPuffs.length > 0) {{
      const dt = dayPetalLastTs > 0 ? Math.min(0.05, (ts - dayPetalLastTs) / 1000) : 0.016;
      dayPetalLastTs = ts;
      dayPetalDrawTs = ts;
      renderDayPetalsFrame(ts / 1000, dt, false);
    }}
    dayPetalRaf = requestAnimationFrame(dayPetalLoop);
  }}

  function syncDayPetalOverlay() {{
    if (!dayPetalCanvas) return;
    if (!isDayPetalThemeActive()) {{
      stopDayPetalLoop();
      return;
    }}
    if (!syncDayPetalBounds()) {{
      stopDayPetalLoop();
      return;
    }}
    if (isDayPetalStaticOnly()) {{
      stopDayPetalLoop();
      renderDayPetalsFrame(0, 0, true);
      return;
    }}
    if (isWindowIdle) {{
      stopDayPetalLoop();
      return;
    }}
    if (!dayPetalRaf) {{
      dayPetalLastTs = 0;
      dayPetalDrawTs = 0;
      dayPetalRaf = requestAnimationFrame(dayPetalLoop);
    }}
  }}

  /* ==========================================================================
     Seasalt Pure-Dandelion Drift & Corner Burst Controller (🌊 海盐蒲公英主轴动效)
     ========================================================================== */
  const SEASALT_DRIFT_TRACKS = [
    // 4 complete/wispy/cluster puff styles + 8 single/twin seed styles = 12 full-canvas gossamer sweeps
    {{ kind: 'puff_full',    cls: 'ss-drift-puff', w: 72, h: 72, left: '5cqw',   bottom: '12cqh', dx: '26cqw', dy: '-76cqh', arc: '-4cqw',  dur: '21.7s', delay: '-5.8s',  op: 0.94, rot0: '-12deg', rot1: '22deg',  swayAnim: 'ss-puff-spin', swayX: '16px', swayR: '20deg', swayDur: '4.8s', swayDelay: '-1.2s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'seed_fan',     cls: 'ss-drift-seed', w: 48, h: 57, left: '14cqw',  bottom: '18cqh', dx: '22cqw', dy: '-70cqh', arc: '3.5cqw', dur: '16.3s', delay: '-9.4s',  op: 0.92, rot0: '-8deg',  rot1: '20deg',  swayAnim: 'ss-dand-sway', swayX: '18px', swayR: '24deg', swayDur: '3.7s', swayDelay: '-1.9s', riseAnim: 'ss-dand-rise-b' }},
    {{ kind: 'seed_orange',  cls: 'ss-drift-seed ss-drift-orange', w: 46, h: 55, left: '21cqw', bottom: '10cqh', dx: '24cqw', dy: '-74cqh', arc: '-3.2cqw', dur: '21.1s', delay: '-14.2s', op: 0.95, rot0: '-6deg', rot1: '24deg', swayAnim: 'ss-dand-sway', swayX: '18px', swayR: '22deg', swayDur: '4.1s', swayDelay: '-0.6s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'seed_breeze',  cls: 'ss-drift-seed', w: 42, h: 50, left: '4cqw',   bottom: '34cqh', dx: '20cqw', dy: '-58cqh', arc: '3.0cqw', dur: '18.9s', delay: '-3.1s',  op: 0.88, rot0: '6deg',   rot1: '-18deg', swayAnim: 'ss-dand-sway', swayX: '15px', swayR: '20deg', swayDur: '4.3s', swayDelay: '-2.5s', riseAnim: 'ss-dand-rise-b' }},
    {{ kind: 'puff_wispy',   cls: 'ss-drift-puff', w: 62, h: 62, left: '27cqw',  bottom: '16cqh', dx: '28cqw', dy: '-72cqh', arc: '4.0cqw', dur: '24.3s', delay: '-11.6s', op: 0.92, rot0: '8deg',   rot1: '-18deg', swayAnim: 'ss-puff-spin', swayX: '15px', swayR: '22deg', swayDur: '5.2s', swayDelay: '-2.1s', riseAnim: 'ss-dand-rise-b' }},
    {{ kind: 'seed_twin',    cls: 'ss-drift-seed', w: 50, h: 54, left: '36cqw',  bottom: '22cqh', dx: '22cqw', dy: '-64cqh', arc: '-2.8cqw',dur: '22.9s', delay: '-16.7s', op: 0.86, rot0: '-10deg', rot1: '16deg',  swayAnim: 'ss-dand-sway', swayX: '14px', swayR: '18deg', swayDur: '4.7s', swayDelay: '-0.9s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'puff_cluster', cls: 'ss-drift-puff', w: 56, h: 56, left: '46cqw',  bottom: '30cqh', dx: '24cqw', dy: '-58cqh', arc: '3.5cqw', dur: '20.7s', delay: '-7.8s',  op: 0.90, rot0: '8deg',   rot1: '-18deg', swayAnim: 'ss-puff-spin', swayX: '14px', swayR: '20deg', swayDur: '4.9s', swayDelay: '-3.0s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'seed_fan',     cls: 'ss-drift-seed', w: 44, h: 52, left: '61cqw',  bottom: '38cqh', dx: '18cqw', dy: '-50cqh', arc: '-2.6cqw',dur: '15.7s', delay: '-4.9s',  op: 0.90, rot0: '4deg',   rot1: '22deg',  swayAnim: 'ss-dand-sway', swayX: '16px', swayR: '24deg', swayDur: '3.5s', swayDelay: '-1.1s', riseAnim: 'ss-dand-rise-b' }},
    {{ kind: 'seed_breeze',  cls: 'ss-drift-seed', w: 40, h: 48, left: '74cqw',  bottom: '44cqh', dx: '14cqw', dy: '-44cqh', arc: '2.2cqw', dur: '17.3s', delay: '-10.5s', op: 0.88, rot0: '-8deg',  rot1: '18deg',  swayAnim: 'ss-dand-sway', swayX: '14px', swayR: '22deg', swayDur: '3.9s', swayDelay: '-2.2s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'puff_full',    cls: 'ss-drift-puff', w: 50, h: 50, left: '82cqw',  bottom: '48cqh', dx: '10cqw', dy: '-40cqh', arc: '-2.0cqw',dur: '26.3s', delay: '-15.4s', op: 0.84, rot0: '-10deg', rot1: '20deg',  swayAnim: 'ss-puff-spin', swayX: '12px', swayR: '18deg', swayDur: '5.1s', swayDelay: '-1.6s', riseAnim: 'ss-dand-rise-b' }},
    {{ kind: 'seed_tiny',    cls: 'ss-drift-seed', w: 34, h: 40, left: '54cqw',  bottom: '16cqh', dx: '22cqw', dy: '-66cqh', arc: '3.0cqw', dur: '19.7s', delay: '-12.8s', op: 0.82, rot0: '10deg',  rot1: '-14deg', swayAnim: 'ss-dand-sway', swayX: '14px', swayR: '18deg', swayDur: '4.5s', swayDelay: '-2.8s', riseAnim: 'ss-dand-rise-a' }},
    {{ kind: 'seed_orange',  cls: 'ss-drift-seed ss-drift-orange', w: 48, h: 57, left: '49cqw', bottom: '20cqh', dx: '24cqw', dy: '-66cqh', arc: '-3.0cqw', dur: '29.7s', delay: '-8.3s', op: 0.94, rot0: '-6deg', rot1: '24deg', swayAnim: 'ss-dand-sway', swayX: '16px', swayR: '24deg', swayDur: '3.8s', swayDelay: '-0.7s', riseAnim: 'ss-dand-rise-b' }},
    // 4 translucent, weightless downward falling feathers (3 white shapes + 1 rare ~1/min orange feather)
    {{ kind: 'feather_long',   cls: 'ss-drift-feather', w: 48, h: 21, left: '16cqw', top: '4cqh', dx: '-6cqw', dy: '82cqh', arc: '3.2cqw',  dur: '20.3s', delay: '-6.4s',  op: 0.66, rot0: '-12deg', rot1: '14deg',  swayAnim: 'ss-feather-sway', swayX: '24px', swayR: '22deg', swayDur: '4.9s', swayDelay: '-1.3s', riseAnim: 'ss-feather-fall' }},
    {{ kind: 'feather_curl',   cls: 'ss-drift-feather', w: 42, h: 23, left: '64cqw', top: '3cqh', dx: '-8cqw', dy: '76cqh', arc: '-2.6cqw', dur: '23.7s', delay: '-13.1s', op: 0.60, rot0: '10deg',  rot1: '-16deg', swayAnim: 'ss-feather-sway', swayX: '22px', swayR: '24deg', swayDur: '5.4s', swayDelay: '-2.7s', riseAnim: 'ss-feather-fall' }},
    {{ kind: 'feather_short',  cls: 'ss-drift-feather', w: 32, h: 17, left: '84cqw', top: '6cqh', dx: '-5cqw', dy: '68cqh', arc: '2.0cqw',  dur: '18.9s', delay: '-2.8s',  op: 0.48, rot0: '-8deg',  rot1: '18deg',  swayAnim: 'ss-feather-sway', swayX: '18px', swayR: '20deg', swayDur: '4.3s', swayDelay: '-0.9s', riseAnim: 'ss-feather-fall' }},
    {{ kind: 'feather_orange', cls: 'ss-drift-feather ss-drift-feather-orange', w: 44, h: 20, left: '34cqw', top: '4cqh', dx: '-7cqw', dy: '80cqh', arc: '2.8cqw', dur: '56.0s', delay: '-9.5s', op: 0.72, rot0: '-8deg', rot1: '14deg', swayAnim: 'ss-feather-sway', swayX: '22px', swayR: '22deg', swayDur: '5.1s', swayDelay: '-1.8s', riseAnim: 'ss-feather-fall-rare' }},
  ];
  let ssBurstTimer = 0;
  let ssNeedWelcomeBurst = true;

  function clearSeasaltBurstTimer() {{
    if (ssBurstTimer) {{
      clearTimeout(ssBurstTimer);
      ssBurstTimer = 0;
    }}
  }}

  function clearSeasaltBurstNodes() {{
    if (!stageEl) return;
    const origin = stageEl.querySelector('#hakimi-stage-seasalt .ss-dandelion-burst-origin');
    if (origin) origin.innerHTML = '';
  }}

  function isSeasaltMotionAllowed() {{
    const reduced = Boolean(dayPetalReducedMq && dayPetalReducedMq.matches);
    return currentTheme === 'seasalt' && !currentPerfMode && !reduced;
  }}

  function triggerSeasaltBurst(forceManual, customCount) {{
    if (!stageEl || !isSeasaltMotionAllowed()) return 0;
    if (!forceManual && isWindowIdle) return 0;
    if (document.documentElement.classList.contains('ss-no-dandelion-burst')) return 0;
    const origin = stageEl.querySelector('#hakimi-stage-seasalt .ss-dandelion-burst-origin');
    if (!origin) return 0;

    // Rustle corner stems & top-left hanging quill + letters briefly on breeze gust
    const swayEl = stageEl.querySelector('#hakimi-stage-seasalt .ss-corner-dandelion-sway');
    if (swayEl) {{
      swayEl.classList.remove('ss-gust');
      void swayEl.offsetWidth;
      swayEl.classList.add('ss-gust');
      setTimeout(() => swayEl.classList.remove('ss-gust'), 1400);
    }}
    const quillGustEl = stageEl.querySelector('#hakimi-stage-seasalt .ss-quill-gust-layer');
    if (quillGustEl) {{
      quillGustEl.classList.remove('ss-gust');
      void quillGustEl.offsetWidth;
      quillGustEl.classList.add('ss-gust');
      setTimeout(() => quillGustEl.classList.remove('ss-gust'), 1650);
    }}
    const letterGustEls = stageEl.querySelectorAll('#hakimi-stage-seasalt .ss-letter-gust-layer');
    for (let i = 0; i < letterGustEls.length; i++) {{
      const lg = letterGustEls[i];
      lg.classList.remove('ss-gust');
      void lg.offsetWidth;
      lg.classList.add('ss-gust');
      setTimeout(() => lg.classList.remove('ss-gust'), 1720);
    }}

    const count = Number.isFinite(customCount) && customCount > 0 ? Math.min(4, Math.round(customCount)) : (Math.random() < 0.55 ? 4 : 3);
    const kinds = ['seed_breeze', 'seed_orange', 'seed_fan', 'seed_twin'];
    for (let i = 0; i < count; i++) {{
      if (origin.children.length >= 8) break;
      const k = kinds[i % kinds.length];
      const svg = SEASALT_DRIFT_ASSETS[k] || SEASALT_DRIFT_ASSETS.seed_fan;
      if (!svg) continue;
      const seed = document.createElement('div');
      seed.className = 'ss-burst-seed';
      const sizeW = k === 'seed_twin' ? 46 : (k === 'seed_orange' ? 42 : 38);
      const sizeH = Math.round(sizeW * (k === 'seed_twin' ? 1.08 : 1.19));
      const durSec = 11.2 + Math.random() * 3.4;
      const delayMs = i * 240 + Math.round(Math.random() * 140);
      const bx1 = 68 + i * 30 + Math.round(Math.random() * 30);
      const by1 = -(115 + i * 26 + Math.round(Math.random() * 34));
      const bx2 = 200 + i * 48 + Math.round(Math.random() * 52);
      const by2 = -(320 + i * 38 + Math.round(Math.random() * 64));
      const br = 22 + Math.round(Math.random() * 24);
      seed.style.width = sizeW + 'px';
      seed.style.height = sizeH + 'px';
      seed.style.setProperty('--ss-bdur', durSec.toFixed(1) + 's');
      seed.style.setProperty('--ss-bdelay', delayMs + 'ms');
      seed.style.setProperty('--ss-bx1', bx1 + 'px');
      seed.style.setProperty('--ss-by1', by1 + 'px');
      seed.style.setProperty('--ss-bx2', bx2 + 'px');
      seed.style.setProperty('--ss-by2', by2 + 'px');
      seed.style.setProperty('--ss-br', br + 'deg');
      seed.style.setProperty('--ss-bop', (0.92 - i * 0.05).toFixed(2));
      seed.style.setProperty('--ss-bsway-dur', (3.5 + i * 0.5).toFixed(1) + 's');
      seed.innerHTML = `<div class="ss-burst-inner">${{svg}}</div>`;
      const cleanup = () => {{
        if (seed.parentNode) seed.parentNode.removeChild(seed);
      }};
      seed.addEventListener('animationend', cleanup, {{ once: true }});
      setTimeout(cleanup, Math.ceil((durSec + 1.2) * 1000) + delayMs);
      origin.appendChild(seed);
    }}
    return count;
  }}

  function scheduleSeasaltBurst() {{
    clearSeasaltBurstTimer();
    if (!isSeasaltMotionAllowed() || isWindowIdle) return;
    if (document.documentElement.classList.contains('ss-no-dandelion-burst')) return;
    const waitMs = ssNeedWelcomeBurst ? 1800 : Math.round(22000 + Math.random() * 14000);
    ssNeedWelcomeBurst = false;
    ssBurstTimer = setTimeout(() => {{
      ssBurstTimer = 0;
      triggerSeasaltBurst(false);
      scheduleSeasaltBurst();
    }}, waitMs);
  }}

  function syncSeasaltDandelionDrift() {{
    if (!stageEl) return;
    const host = stageEl.querySelector('#hakimi-stage-seasalt .ss-ambient-drift');
    const reduced = Boolean(dayPetalReducedMq && dayPetalReducedMq.matches);
    if (reduced) {{
      // Reduced motion: do not load ambient drift nodes into DOM at all
      if (host && host.children.length > 0) {{
        host.innerHTML = '';
        delete host.dataset.mounted;
      }}
      clearSeasaltBurstTimer();
      clearSeasaltBurstNodes();
      return;
    }}
    if (currentTheme !== 'seasalt' || currentPerfMode) {{
      if (currentTheme !== 'seasalt') ssNeedWelcomeBurst = true;
      clearSeasaltBurstTimer();
      clearSeasaltBurstNodes();
      return;
    }}
    if (host && host.dataset.mounted !== '1') {{
      const frag = document.createDocumentFragment();
      for (let i = 0; i < SEASALT_DRIFT_TRACKS.length; i++) {{
        const t = SEASALT_DRIFT_TRACKS[i];
        const svg = SEASALT_DRIFT_ASSETS[t.kind];
        if (!svg) continue;
        const item = document.createElement('div');
        item.className = 'ss-drift-item ' + t.cls;
        item.style.width = t.w + 'px';
        item.style.height = t.h + 'px';
        item.style.left = t.left;
        if (t.top) {{
          item.style.top = t.top;
        }} else {{
          item.style.bottom = t.bottom;
        }}
        item.style.setProperty('--ss-dx', t.dx);
        item.style.setProperty('--ss-dy', t.dy);
        item.style.setProperty('--ss-arc', t.arc);
        item.style.setProperty('--ss-dur', t.dur);
        item.style.setProperty('--ss-delay', t.delay);
        item.style.setProperty('--ss-op', String(t.op));
        item.style.setProperty('--ss-rot0', t.rot0);
        item.style.setProperty('--ss-rot1', t.rot1);
        item.style.setProperty('--ss-sway-anim', t.swayAnim);
        item.style.setProperty('--ss-sway-x', t.swayX);
        item.style.setProperty('--ss-sway-r', t.swayR);
        item.style.setProperty('--ss-sway-dur', t.swayDur);
        item.style.setProperty('--ss-sway-delay', t.swayDelay);
        item.style.setProperty('--ss-rise-anim', t.riseAnim);
        item.innerHTML = `<div class="ss-drift-inner">${{svg}}</div>`;
        frag.appendChild(item);
      }}
      host.appendChild(frag);
      host.dataset.mounted = '1';
    }}
    if (isWindowIdle) {{
      clearSeasaltBurstTimer();
    }} else {{
      scheduleSeasaltBurst();
    }}
  }}

  window.__seasaltDrift = {{
    set(opts) {{
      const o = opts || {{}};
      const root = document.documentElement;
      if (typeof o.puffs === 'boolean') root.classList.toggle('ss-no-puffs', !o.puffs);
      if (typeof o.seeds === 'boolean') root.classList.toggle('ss-no-seeds', !o.seeds);
      if (typeof o.feathers === 'boolean') root.classList.toggle('ss-no-feathers', !o.feathers);
      if (typeof o.burst === 'boolean') root.classList.toggle('ss-no-dandelion-burst', !o.burst);
      syncSeasaltDandelionDrift();
      return window.__seasaltDrift.status();
    }},
    triggerBurst() {{
      return triggerSeasaltBurst(true);
    }},
    status() {{
      const root = document.documentElement;
      const host = stageEl ? stageEl.querySelector('#hakimi-stage-seasalt .ss-ambient-drift') : null;
      const origin = stageEl ? stageEl.querySelector('#hakimi-stage-seasalt .ss-dandelion-burst-origin') : null;
      return {{
        active: isSeasaltMotionAllowed(),
        perfMode: currentPerfMode,
        reducedMotion: Boolean(dayPetalReducedMq && dayPetalReducedMq.matches),
        idle: isWindowIdle,
        mountedCount: host ? host.children.length : 0,
        activeBurstCount: origin ? origin.children.length : 0,
        puffsEnabled: !root.classList.contains('ss-no-puffs'),
        seedsEnabled: !root.classList.contains('ss-no-seeds'),
        feathersEnabled: !root.classList.contains('ss-no-feathers'),
        burstEnabled: !root.classList.contains('ss-no-dandelion-burst'),
      }};
    }},
  }};

  function findSeasaltSendBtn(comp) {{
    if (!comp || !comp.querySelectorAll) return null;
    const cr = comp.getBoundingClientRect();
    if (cr.width < 120) return null;
    const btns = comp.querySelectorAll('button');
    let best = null;
    let bestRight = -Infinity;
    for (let i = 0; i < btns.length; i++) {{
      const b = btns[i];
      const br = b.getBoundingClientRect();
      if (br.width < 20 || br.width > 52 || br.height < 20 || br.height > 52 || Math.abs(br.width - br.height) > 14) continue;
      if (br.left < cr.left + cr.width * 0.55 || br.bottom < cr.bottom - 64) continue;
      if (b.hasAttribute('aria-haspopup') || b.hasAttribute('aria-expanded') || b.getAttribute('role') === 'combobox') continue;
      if ((b.textContent || '').trim().length > 2) continue;
      const lbl = (b.getAttribute('aria-label') || '') + ' ' + (b.getAttribute('title') || '') + ' ' + (b.getAttribute('data-testid') || '') + ' ' + (b.getAttribute('data-test-id') || '');
      if (/stop|停止|cancel|取消|voice|语音|mic|麦克风|live|实时|audio|音频|dictat|attach|upload|附件|模型|model|orchestrator/i.test(lbl)) continue;
      const isSubmit = (b.getAttribute('type') || '').toLowerCase() === 'submit';
      const hasSendLabel = /send|发送|submit|提交/i.test(lbl);
      if (!isSubmit && !hasSendLabel) continue;
      if (br.right > bestRight) {{
        bestRight = br.right;
        best = b;
      }}
    }}
    return best;
  }}

  function syncComposerSendBtn(comp) {{
    const activeBtn = (currentTheme !== 'off' && comp) ? findSeasaltSendBtn(comp) : null;
    const prevBtns = document.querySelectorAll('[data-hk-send-btn="1"]');
    for (let i = 0; i < prevBtns.length; i++) {{
      if (prevBtns[i] !== activeBtn) prevBtns[i].removeAttribute('data-hk-send-btn');
    }}
    if (activeBtn && activeBtn.getAttribute('data-hk-send-btn') !== '1') {{
      activeBtn.setAttribute('data-hk-send-btn', '1');
    }}
    return activeBtn;
  }}

  function findSeasaltRightAnchorBtn(comp) {{
    const sendBtn = findSeasaltSendBtn(comp);
    if (sendBtn) return sendBtn;
    if (!comp || !comp.querySelectorAll) return null;
    const r = comp.getBoundingClientRect();
    const btns = comp.querySelectorAll('button, [role="button"]');
    let best = null;
    let bestRight = -Infinity;
    for (let i = 0; i < btns.length; i++) {{
      const b = btns[i];
      const br = b.getBoundingClientRect();
      if (br.width < 20 || br.height < 20) continue;
      if (br.bottom < r.bottom - 56) continue;
      if (br.right > bestRight) {{
        bestRight = br.right;
        best = b;
      }}
    }}
    return best;
  }}

  function composerHasText(comp) {{
    if (!comp) return false;
    let hasText = false;
    const fields = comp.querySelectorAll('textarea, input:not([type="hidden"]):not([type="checkbox"]):not([type="radio"]), [contenteditable="true"]');
    for (let i = 0; i < fields.length; i++) {{
      const f = fields[i];
      const v = typeof f.value === 'string' ? f.value : (f.textContent || '');
      if (v.trim().length > 0) {{
        hasText = true;
        break;
      }}
    }}
    comp.setAttribute('data-hk-ss-has-text', hasText ? '1' : '0');
    return hasText;
  }}

  function hideSeasaltComposerDecor() {{
    if (ssComposerBadgeEl) {{
      ssComposerBadgeEl.style.visibility = 'hidden';
      ssComposerBadgeEl.style.opacity = '0';
      ssComposerBadgeEl.classList.remove('is-focused');
    }}
    if (ssComposerSigEl) {{
      ssComposerSigEl.style.visibility = 'hidden';
      ssComposerSigEl.classList.remove('is-visible', 'is-focused', 'ss-sig-stamping');
    }}
  }}

  function syncSeasaltComposerDecor() {{
    if (!ssComposerBadgeEl || !ssComposerSigEl) return;
    if (currentTheme !== 'seasalt') {{
      hideSeasaltComposerDecor();
      return;
    }}
    const comp = findActiveComposerEl();
    if (!comp) {{
      hideSeasaltComposerDecor();
      return;
    }}
    const r = comp.getBoundingClientRect();
    if (isDayPetalOccluded(comp, r)) {{
      hideSeasaltComposerDecor();
      return;
    }}
    if (typeof ResizeObserver === 'function') {{
      if (!ssComposerRo) {{
        ssComposerRo = new ResizeObserver(() => {{
          if (currentTheme === 'seasalt') syncSeasaltComposerDecor();
        }});
      }}
      if (ssComposerRoTarget !== comp) {{
        ssComposerRo.disconnect();
        ssComposerRo.observe(comp);
        ssComposerRoTarget = comp;
      }}
    }}

    const isFocused = Boolean(comp.matches && comp.matches(':focus-within'));
    composerHasText(comp);

    ssComposerBadgeEl.style.left = Math.round(r.right - 44) + 'px';
    ssComposerBadgeEl.style.top = Math.round(r.top - 11) + 'px';
    ssComposerBadgeEl.style.visibility = 'visible';
    ssComposerBadgeEl.style.opacity = '1';
    ssComposerBadgeEl.classList.toggle('is-focused', isFocused);

    syncComposerSendBtn(comp);
    const anchorBtn = findSeasaltRightAnchorBtn(comp);
    if (anchorBtn) {{
      const br = anchorBtn.getBoundingClientRect();
      const sendMidY = (br.top + br.bottom) * 0.5;
      const minX = r.left + 14;
      const maxX = br.left - 8;
      if (r.width >= 440 && maxX - minX >= 144) {{
        const occupied = [];
        const rowNodes = comp.querySelectorAll('button, [role="button"], [role="combobox"], a, span, svg');
        for (let i = 0; i < rowNodes.length; i++) {{
          const el = rowNodes[i];
          if (el === anchorBtn || anchorBtn.contains(el)) continue;
          const tag = (el.tagName || '').toUpperCase();
          const role = el.getAttribute('role') || '';
          if (el.children.length > 0 && tag !== 'BUTTON' && tag !== 'SVG' && tag !== 'A' && role !== 'button' && role !== 'combobox') continue;
          const er = el.getBoundingClientRect();
          if (er.width <= 0 || er.height <= 0 || er.width >= r.width * 0.55) continue;
          if (Math.abs((er.top + er.bottom) * 0.5 - sendMidY) > 22) continue;
          const a = Math.max(minX, er.left);
          const b = Math.min(maxX, er.right);
          if (b > a) occupied.push([a, b]);
        }}
        occupied.sort((u, v) => u[0] - v[0]);
        const merged = [];
        for (let i = 0; i < occupied.length; i++) {{
          const iv = occupied[i];
          if (!merged.length || iv[0] > merged[merged.length - 1][1] + 2) {{
            merged.push([iv[0], iv[1]]);
          }} else if (iv[1] > merged[merged.length - 1][1]) {{
            merged[merged.length - 1][1] = iv[1];
          }}
        }}
        let cursor = minX;
        let gapStart = minX;
        let gapEnd = minX;
        for (let i = 0; i < merged.length; i++) {{
          if (merged[i][0] - cursor > gapEnd - gapStart) {{
            gapStart = cursor;
            gapEnd = merged[i][0];
          }}
          if (merged[i][1] > cursor) cursor = merged[i][1];
        }}
        if (maxX - cursor > gapEnd - gapStart) {{
          gapStart = cursor;
          gapEnd = maxX;
        }}
        if (gapEnd - gapStart >= 144) {{
          const idealLeft = r.left + (r.width - 128) * 0.5;
          const sigLeft = Math.round(Math.max(gapStart + 8, Math.min(gapEnd - 128 - 8, idealLeft)));
          ssComposerSigEl.style.left = sigLeft + 'px';
          ssComposerSigEl.style.top = Math.round(br.top + (br.height - 22) * 0.5) + 'px';
          ssComposerSigEl.style.visibility = 'visible';
          ssComposerSigEl.classList.add('is-visible');
          ssComposerSigEl.classList.toggle('is-focused', isFocused);
          return;
        }}
      }}
    }}
    ssComposerSigEl.style.visibility = 'hidden';
    ssComposerSigEl.classList.remove('is-visible', 'is-focused');
  }}

  function triggerSeasaltWaxStamp(comp) {{
    if (currentTheme !== 'seasalt' || currentPerfMode || isWindowIdle) return false;
    if (dayPetalReducedMq && dayPetalReducedMq.matches) return false;
    const targetComp = comp || findActiveComposerEl();
    if (!targetComp) return false;
    const sendBtn = findSeasaltSendBtn(targetComp);
    if (!sendBtn || sendBtn.disabled || sendBtn.getAttribute('aria-disabled') === 'true') return false;

    sendBtn.classList.remove('ss-wax-stamping');
    void sendBtn.offsetWidth;
    sendBtn.classList.add('ss-wax-stamping');
    if (ssStampBtnTimer) clearTimeout(ssStampBtnTimer);
    ssStampBtnTimer = setTimeout(() => {{
      sendBtn.classList.remove('ss-wax-stamping');
      ssStampBtnTimer = 0;
    }}, 340);

    if (ssComposerSigEl && ssComposerSigEl.classList.contains('is-visible')) {{
      ssComposerSigEl.classList.remove('ss-sig-stamping');
      void ssComposerSigEl.offsetWidth;
      ssComposerSigEl.classList.add('ss-sig-stamping');
      if (ssStampSigTimer) clearTimeout(ssStampSigTimer);
      ssStampSigTimer = setTimeout(() => {{
        if (ssComposerSigEl) ssComposerSigEl.classList.remove('ss-sig-stamping');
        ssStampSigTimer = 0;
      }}, 360);
    }}
    const nowTs = Date.now();
    if (nowTs - ssLastSendBreezeTs >= 1400) {{
      ssLastSendBreezeTs = nowTs;
      triggerSeasaltBurst(false, 2);
    }}
    return true;
  }}

  window.__seasaltComposer = {{
    sync: syncSeasaltComposerDecor,
    triggerStamp() {{
      return triggerSeasaltWaxStamp(findActiveComposerEl());
    }},
    status() {{
      const comp = findActiveComposerEl();
      return {{
        active: currentTheme === 'seasalt',
        perfMode: currentPerfMode,
        reducedMotion: Boolean(dayPetalReducedMq && dayPetalReducedMq.matches),
        idle: isWindowIdle,
        hasText: Boolean(comp && comp.getAttribute('data-hk-ss-has-text') === '1'),
        focused: Boolean(comp && comp.matches && comp.matches(':focus-within')),
        badgeVisible: Boolean(ssComposerBadgeEl && ssComposerBadgeEl.style.visibility === 'visible'),
        sigVisible: Boolean(ssComposerSigEl && ssComposerSigEl.classList.contains('is-visible')),
      }};
    }},
  }};

  function applyPerfMode(on) {{
    currentPerfMode = Boolean(on);
    document.documentElement.classList.toggle('hakimi-perf-mode', currentPerfMode);
    try {{
      localStorage.setItem(PERF_MODE_KEY, currentPerfMode ? '1' : '0');
    }} catch (_) {{}}
    const pBtn = document.getElementById('hakimi-perf-toggle');
    if (pBtn) {{
      pBtn.textContent = currentPerfMode ? '⚡ 性能' : '✨ 动效';
      pBtn.title = currentPerfMode
        ? '当前：⚡ 性能模式（已关闭全部动画、SMIL 与实时毛玻璃，大幅降低 GPU；点击恢复动效）'
        : '当前：✨ 动效模式（点击开启 ⚡ 性能模式以大幅降低 GPU 占用）';
    }}
    syncSvgSmilAnimations();
    syncDayPetalOverlay();
    syncSeasaltDandelionDrift();
    syncSeasaltComposerDecor();
    syncControlsPosition();
  }}

  function applyThemeState(mode, goldenVariant) {{
    const nextMode = THEME_ORDER.includes(mode) ? mode : 'star';
    const nextVariant = goldenVariant === 'light' ? 'light' : 'dark';
    currentTheme = nextMode;
    currentGoldenVariant = nextVariant;

    const wantLightUi = nextMode === 'seasalt' || (nextMode === 'golden' && nextVariant === 'light');
    const root = document.documentElement;
    root.classList.toggle('hakimi-theme-on', nextMode !== 'off');
    root.classList.toggle('hakimi-skin-star', nextMode === 'star');
    root.classList.toggle('hakimi-skin-golden', nextMode === 'golden');
    root.classList.toggle('hakimi-skin-seasalt', nextMode === 'seasalt');
    root.classList.toggle('hakimi-golden-dark', nextMode === 'golden' && nextVariant === 'dark');
    root.classList.toggle('hakimi-golden-light', nextMode === 'golden' && nextVariant === 'light');
    root.classList.toggle('hakimi-light-ui', wantLightUi);
    syncNativeTheme(nextMode, nextVariant);

    try {{
      localStorage.setItem(THEME_STORAGE_KEY, nextMode);
      localStorage.setItem(GOLDEN_VARIANT_KEY, nextVariant);
    }} catch (_) {{}}

    const btn = document.getElementById('hakimi-theme-toggle');
    if (btn) btn.textContent = THEME_LABELS[nextMode];
    const gBtn = document.getElementById('hakimi-golden-mode-toggle');
    if (gBtn) {{
      gBtn.textContent = nextVariant === 'light' ? '🌤 白昼' : '🌙 暖夜';
      gBtn.title = nextVariant === 'light' ? '当前：金色黄昏·白昼（已同步原生浅色，点击切暖夜）' : '当前：金色黄昏·暖夜（点击同步切白昼）';
    }}
    if (!wantLightUi) {{
      clearDayButtonContrast();
    }}
    if (nextMode !== 'off') {{
      if (nextMode === 'star') lastStarKey = '';
      syncStageGeometry(nextMode === 'star');
      scheduleScan();
    }}
    syncSvgSmilAnimations();
    syncDayPetalOverlay();
    syncSeasaltDandelionDrift();
    syncComposerSendBtn(findActiveComposerEl());
    syncSeasaltComposerDecor();
    syncControlsPosition();
  }}

  function mount() {{
    if (document.getElementById('hakimi-theme-style')) return;
    isNativeLightApp = detectNativeLightApp();

    const style = document.createElement('style');
    style.id = 'hakimi-theme-style';
    style.textContent = CSS_TEXT;
    document.head.append(style);

    stageEl = document.createElement('div');
    stageEl.id = 'hakimi-theme-stage';
    stageEl.innerHTML =
      '<div id="hakimi-stage-star">' +
      '  <canvas class="hk-bg-canvas" data-asset="backdrop"></canvas>' +
      '  <canvas class="hk-stars-canvas"></canvas>' +
         BG_SVG +
      '  <div class="hk-meteor"></div>' +
      '  <div class="hk-props-layer">' +
      '    <canvas class="hk-prop hk-ribbon" data-asset="ribbon"></canvas>' +
      '    <div class="hk-pendant-wrap"><div class="hk-pendant-cord"></div><canvas class="hk-pendant" data-asset="pendant"></canvas></div>' +
      '    <div class="hk-hourglass-unit">' +
      '      <div class="hk-hg-thread"></div>' +
             HG_ANCHOR_SVG +
      '      <div class="hk-hg-glow"></div>' +
             HG_RING_SVG +
      '      <canvas class="hk-hourglass" data-asset="hourglass"></canvas>' +
      '    </div>' +
      '    <div class="hk-bl-group">' +
      '      <canvas class="hk-cat" data-asset="cat"></canvas>' +
      '      <div class="hk-lantern-wrap"><div class="hk-lantern-glow"></div><canvas class="hk-lantern" data-asset="lantern"></canvas></div>' +
      '    </div>' +
      '    <div class="hk-hero-unit">' +
             HERO_BACK_SVG +
      '      <div class="hk-hero hk-hero-rig">' +
      '        <div class="hk-hero-layer hk-hero-back-l"><canvas data-asset="hero_back_l"></canvas></div>' +
      '        <div class="hk-hero-layer hk-hero-back-r"><canvas data-asset="hero_back_r"></canvas></div>' +
      '        <div class="hk-hero-layer hk-hero-body"><canvas data-asset="hero_body"></canvas></div>' +
      '        <div class="hk-hero-layer hk-hero-head-group">' +
      '          <div class="hk-hero-layer hk-hero-ear-l"><canvas data-asset="hero_ear_l"></canvas></div>' +
      '          <div class="hk-hero-layer hk-hero-ear-r"><canvas data-asset="hero_ear_r"></canvas></div>' +
      '          <div class="hk-hero-layer hk-hero-ahoge"><canvas data-asset="hero_ahoge"></canvas></div>' +
      '          <div class="hk-hero-layer hk-hero-front-lock"><canvas data-asset="hero_front_lock"></canvas></div>' +
      '          <div class="hk-hero-layer hk-hero-head"><canvas data-asset="hero_head"></canvas></div>' +
      '        </div>' +
      '      </div>' +
             HERO_FRONT_SVG +
      '    </div>' +
      '  </div>' +
         BOKEH_HTML +
      '  <div class="hk-reading-veil"></div>' +
         FRAME_SVG +
      '</div>' +
      '<div id="hakimi-stage-golden">' +
         GOLDEN_STAGE_HTML +
      '</div>' +
      '<div id="hakimi-stage-seasalt">' +
         SEASALT_STAGE_HTML +
      '</div>';
    topChromeBgEl = document.createElement('div');
    topChromeBgEl.id = 'hakimi-top-chrome-bg';
    topChromeBgEl.setAttribute('aria-hidden', 'true');
    document.body.prepend(stageEl);
    document.body.prepend(topChromeBgEl);
    starsCanvasEl = stageEl.querySelector('.hk-stars-canvas');

    stageEl.querySelectorAll('canvas[data-asset]').forEach((cv) => {{
      const key = cv.getAttribute('data-asset');
      paintCutoutCanvas(cv, key, ASSETS[key]);
    }});

    controlsEl = document.createElement('div');
    controlsEl.id = 'hakimi-theme-controls';

    const pBtn = document.createElement('button');
    pBtn.id = 'hakimi-perf-toggle';
    pBtn.type = 'button';
    pBtn.addEventListener('click', () => {{
      applyPerfMode(!currentPerfMode);
    }});

    const gBtn = document.createElement('button');
    gBtn.id = 'hakimi-golden-mode-toggle';
    gBtn.type = 'button';
    gBtn.addEventListener('click', () => {{
      applyThemeState('golden', currentGoldenVariant === 'light' ? 'dark' : 'light');
    }});

    const btn = document.createElement('button');
    btn.id = 'hakimi-theme-toggle';
    btn.type = 'button';
    btn.title = '循环切换独立主题：✦ 星轨皮肤 → ☀ 金色黄昏 → 🌊 海盐信笺 → ✧ 原版';
    btn.addEventListener('click', () => {{
      const idx = THEME_ORDER.indexOf(currentTheme);
      const next = THEME_ORDER[(idx + 1) % THEME_ORDER.length];
      applyThemeState(next, currentGoldenVariant);
    }});

    controlsEl.append(pBtn, gBtn, btn);
    document.body.append(controlsEl);

    dayPetalCanvas = document.createElement('canvas');
    dayPetalCanvas.id = 'hakimi-day-petal-canvas';
    dayPetalCanvas.setAttribute('aria-hidden', 'true');
    document.body.append(dayPetalCanvas);

    ssComposerBadgeEl = document.createElement('div');
    ssComposerBadgeEl.id = 'hakimi-ss-composer-badge';
    ssComposerBadgeEl.setAttribute('aria-hidden', 'true');
    ssComposerBadgeEl.innerHTML = SEASALT_COMPOSER_ASSETS.corner_badge_svg || '';
    document.body.append(ssComposerBadgeEl);

    ssComposerSigEl = document.createElement('div');
    ssComposerSigEl.id = 'hakimi-ss-composer-sig';
    ssComposerSigEl.setAttribute('aria-hidden', 'true');
    ssComposerSigEl.innerHTML = SEASALT_COMPOSER_ASSETS.sig_dreams_svg || '';
    document.body.append(ssComposerSigEl);

    if (dayPetalReducedMq && typeof dayPetalReducedMq.addEventListener === 'function') {{
      dayPetalReducedMq.addEventListener('change', () => {{
        syncDayPetalOverlay();
        syncSeasaltDandelionDrift();
        syncSeasaltComposerDecor();
      }});
    }}
    let earPerkTimer = 0;
    const triggerHakimiEarPerk = () => {{
      if (currentTheme !== 'star' || currentPerfMode || isWindowIdle || !stageEl) return;
      const rig = stageEl.querySelector('.hk-hero-rig');
      if (!rig) return;
      rig.classList.remove('hk-hero-alert');
      void rig.offsetWidth;
      rig.classList.add('hk-hero-alert');
      if (earPerkTimer) clearTimeout(earPerkTimer);
      earPerkTimer = setTimeout(() => {{
        rig.classList.remove('hk-hero-alert');
        earPerkTimer = 0;
      }}, 900);
    }};
    let candleJumpTimer = 0;
    const triggerGoldenNightCandleJump = () => {{
      if (currentTheme !== 'golden' || currentGoldenVariant !== 'dark' || currentPerfMode || isWindowIdle || !stageEl) return;
      if (dayPetalReducedMq && dayPetalReducedMq.matches) return;
      const halo = stageEl.querySelector('#hakimi-stage-golden .gh-candle-halo-group');
      if (!halo) return;
      halo.classList.remove('gh-candle-jump');
      void halo.offsetWidth;
      halo.classList.add('gh-candle-jump');
      if (candleJumpTimer) clearTimeout(candleJumpTimer);
      candleJumpTimer = setTimeout(() => {{
        halo.classList.remove('gh-candle-jump');
        candleJumpTimer = 0;
      }}, 700);
    }};
    document.addEventListener('input', (ev) => {{
      const t = ev.target;
      const comp = t && t.closest && t.closest('[data-hk-surface="composer"], .surface-composer');
      if (comp) {{
        puffDayPetals(2);
        syncSeasaltComposerDecor();
      }}
    }}, true);
    document.addEventListener('focusin', (ev) => {{
      const t = ev.target;
      if (currentTheme === 'seasalt' || (t && t.closest && t.closest('[data-hk-surface="composer"], .surface-composer'))) {{
        syncSeasaltComposerDecor();
      }}
    }}, true);
    document.addEventListener('focusout', (ev) => {{
      if (currentTheme === 'seasalt') {{
        syncSeasaltComposerDecor();
        requestAnimationFrame(syncSeasaltComposerDecor);
      }}
    }}, true);
    document.addEventListener('keydown', (ev) => {{
      const comp = ev && ev.target && ev.target.closest && ev.target.closest('[data-hk-surface="composer"], .surface-composer');
      if (ev && ev.key === 'Enter' && !ev.shiftKey && comp) {{
        puffDayPetals(9);
        triggerHakimiEarPerk();
        triggerGoldenNightCandleJump();
        if (composerHasText(comp)) triggerSeasaltWaxStamp(comp);
        syncSeasaltComposerDecor();
      }}
    }}, true);

    const savedState = readSavedThemeState();
    applyThemeState(savedState.mode, savedState.goldenVariant);
    applyPerfMode(readSavedPerfMode());
    requestAnimationFrame(syncControlsPosition);
    syncWindowIdleState();
    syncDayPetalOverlay();
    syncSeasaltDandelionDrift();
    syncSeasaltComposerDecor();
    document.addEventListener('visibilitychange', syncWindowIdleState);
    window.addEventListener('blur', syncWindowIdleState);
    window.addEventListener('focus', syncWindowIdleState);
    const bootEl = document.getElementById('hakimi-boot-light');
    if (bootEl) bootEl.remove();
    installNativeThemeGuard();
    setupFileContextMenu();

    const isOwnNode = (n) => Boolean(
      n && n.nodeType === 1 && (
        HK_OWN_IDS.has(n.id) ||
        (stageEl && stageEl.contains(n)) ||
        (topChromeBgEl && topChromeBgEl.contains(n)) ||
        (controlsEl && controlsEl.contains(n))
      )
    );
    const layoutMutationAttrs = new Set(['style', 'class', 'hidden', 'aria-expanded']);

    document.addEventListener('keydown', (ev) => {{
      if (!ev || ev.repeat || isOwnNode(ev.target)) return;
      if (ev.ctrlKey || ev.metaKey || ev.altKey) {{
        startGeometryTrack(520);
        scheduleScan();
      }}
    }}, true);

    document.addEventListener('click', (ev) => {{
      if (ev.target && isOwnNode(ev.target)) return;
      const comp = ev.target && ev.target.closest && ev.target.closest('[data-hk-surface="composer"], .surface-composer');
      if (comp) {{
        const sendBtn = findSeasaltSendBtn(comp);
        if (sendBtn && (sendBtn === ev.target || sendBtn.contains(ev.target)) && composerHasText(comp)) {{
          if (currentTheme === 'seasalt') triggerSeasaltWaxStamp(comp);
          else if (currentTheme === 'golden' && currentGoldenVariant === 'dark') triggerGoldenNightCandleJump();
        }}
      }}
      startGeometryTrack(520);
      scheduleScan();
    }}, {{ passive: true, capture: true }});

    const handleLayoutTransition = (ev) => {{
      const target = ev.target;
      if (!target || target.nodeType !== 1 || isOwnNode(target)) return;
      const now = performance.now();
      if ((ev.type === 'transitionrun' || ev.type === 'animationstart') && now - lastGeoEventTs < 40) return;
      lastGeoEventTs = now;
      const vh = window.innerHeight || 1080;
      if (!isLayoutSizedTransitionTarget(target, vh)) return;
      registerGeometryCandidate(target);
      syncStageGeometry(false);
      startGeometryTrack(520);
    }};
    document.addEventListener('transitionrun', handleLayoutTransition, true);
    document.addEventListener('animationstart', handleLayoutTransition, true);
    document.addEventListener('transitionend', handleLayoutTransition, true);
    document.addEventListener('animationend', handleLayoutTransition, true);

    const mo = new MutationObserver((records) => {{
      let needScan = false;
      let layoutDirty = false;
      const vw = window.innerWidth || 1920;
      const vh = window.innerHeight || 1080;
      for (let i = 0; i < records.length; i++) {{
        const rec = records[i];
        if (isOwnNode(rec.target)) continue;
        if (rec.type === 'childList') {{
          let hasExternal = false;
          for (let j = 0; j < rec.addedNodes.length; j++) {{
            const added = rec.addedNodes[j];
            if (isOwnNode(added)) continue;
            hasExternal = true;
            if (added.nodeType === 1) {{
              if (isPanelLikeElement(added) || isRightPaneCandidate(added, vw, vh)) {{
                registerGeometryCandidate(added);
                layoutDirty = true;
              }} else if (added.parentElement && isRightPaneCandidate(added.parentElement, vw, vh)) {{
                registerGeometryCandidate(added.parentElement);
                layoutDirty = true;
              }}
            }}
          }}
          if (!hasExternal) {{
            for (let j = 0; j < rec.removedNodes.length; j++) {{
              const removed = rec.removedNodes[j];
              if (isOwnNode(removed)) continue;
              hasExternal = true;
              if (removed.nodeType === 1 && isPanelLikeElement(removed)) layoutDirty = true;
            }}
          }}
          if (hasExternal) needScan = true;
        }} else {{
          const attr = rec.attributeName;
          if (layoutMutationAttrs.has(attr) && !isLargeLayoutMutationTarget(rec.target, vh)) continue;
          needScan = true;
          if (isLargeLayoutMutationTarget(rec.target, vh) || isPanelLikeElement(rec.target)) {{
            registerGeometryCandidate(rec.target);
            layoutDirty = true;
          }}
        }}
      }}
      if (needScan) {{
        if (layoutDirty) {{
          syncStageGeometry(false);
          startGeometryTrack(520);
        }}
        scheduleScan();
      }}
    }});
    mo.observe(document.body, {{
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ['aria-selected', 'aria-current', 'aria-expanded', 'data-active', 'data-state', 'hidden', 'style', 'class'],
    }});
    window.addEventListener('resize', () => {{
      syncStageGeometry(false);
      startGeometryTrack(260);
      scheduleScan();
    }}, {{ passive: true }});
  }}

{file_ctx_js}

  if (document.body && document.head) mount();
  else document.addEventListener('DOMContentLoaded', mount, {{ once: true }});
}})();"""
    return js.encode("utf-8")


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _resolve_asar_candidate(raw: str | Path | None) -> Path | None:
    if not raw:
        return None
    p = Path(str(raw).strip().strip('"').strip("'"))
    if p.is_file() and p.name.lower() == "app.asar":
        return p
    if p.is_file() and p.suffix.lower() == ".exe":
        cand = p.parent / "resources" / "app.asar"
        if cand.is_file():
            return cand
    if p.is_dir():
        for sub in (p / "resources" / "app.asar", p / "app.asar"):
            if sub.is_file():
                return sub
    return None


def _find_asar_via_registry() -> list[Path]:
    found = []
    if os.name != "nt":
        return found
    try:
        import winreg
        roots = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for hive, subkey in roots:
            try:
                with winreg.OpenKey(hive, subkey) as key:
                    count = winreg.QueryInfoKey(key)[0]
                    for i in range(count):
                        try:
                            name = winreg.EnumKey(key, i)
                            with winreg.OpenKey(key, name) as sk:
                                try:
                                    disp, _ = winreg.QueryValueEx(sk, "DisplayName")
                                except OSError:
                                    disp = name
                                if "antigravity" not in str(disp).lower():
                                    continue
                                for val_name in ("InstallLocation", "DisplayIcon"):
                                    try:
                                        val, _ = winreg.QueryValueEx(sk, val_name)
                                        val_clean = str(val).split(",")[0].strip().strip('"')
                                        c = _resolve_asar_candidate(val_clean)
                                        if c and c not in found:
                                            found.append(c)
                                    except OSError:
                                        pass
                        except OSError:
                            continue
            except OSError:
                continue
    except Exception:
        pass
    return found


def find_asar(explicit: str | None = None) -> Path:
    if explicit:
        c = _resolve_asar_candidate(explicit)
        if c:
            return c
        raise FileNotFoundError(f"指定的路径下未找到 app.asar：{explicit}")

    env_path = os.environ.get("ANTIGRAVITY_ASAR")
    if env_path:
        c = _resolve_asar_candidate(env_path)
        if c:
            return c

    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/antigravity/resources/app.asar",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Antigravity/resources/app.asar",
        Path(os.environ.get("ProgramFiles", "")) / "Antigravity/resources/app.asar",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Antigravity/resources/app.asar",
        Path("/Applications/Antigravity.app/Contents/Resources/app.asar"),
    ]
    for p in candidates:
        if p and p.is_file():
            return p

    for p in _find_asar_via_registry():
        if p.is_file():
            return p

    raise FileNotFoundError(
        "未自动找到 Antigravity 的 resources/app.asar。\n"
        "请把 Antigravity.exe 或 resources\\app.asar 直接拖到 install.bat 上运行，\n"
        "或通过命令行传入路径：python hakimi_theme_patch.py install <Antigravity安装目录或app.asar路径>"
    )


def walk_entries(files: dict):
    for entry in files.values():
        if "files" in entry:
            yield from walk_entries(entry["files"])
        elif "offset" in entry:
            yield entry


def unpack_asar(archive: bytes):
    marker, header_size, padded, length = struct.unpack_from("<4I", archive)
    if marker != 4 or padded + 4 != header_size or not (16 + length <= 8 + header_size <= len(archive)):
        raise ValueError("无法识别 ASAR 文件头")
    tree = json.loads(archive[16 : 16 + length])
    return tree, archive[8 + header_size :]


def patch_preload(old: bytes, installing: bool, inject_js: bytes = b"") -> bytes:
    if BEGIN in old or END in old:
        if old.count(BEGIN) != 1 or old.count(END) != 1:
            raise ValueError("检测到不完整的旧皮肤补丁标记")
        left, _, tail = old.partition(BEGIN)
        _, match, right = tail.partition(END)
        if not match:
            raise ValueError("检测到不匹配的旧皮肤补丁标记")
        clean = left + right
    else:
        clean = old
    return (clean + BEGIN + inject_js + END) if installing else clean


def transform_asar(archive: bytes, action: str, inject_js: bytes = b"") -> bytes:
    tree, payload = unpack_asar(archive)
    files = tree["files"]

    def read_entry(entry):
        off = int(entry["offset"])
        return payload[off : off + entry["size"]]

    pkg = json.loads(read_entry(files["package.json"]))
    if pkg.get("name") != "antigravity":
        raise ValueError(f"目标 app.asar 不是 Antigravity（name={pkg.get('name')}）")

    pre = files["dist"]["files"]["preload.js"]
    orig_pre = read_entry(pre)
    has_sticker = STICKER_MARKER in orig_pre
    has_theme = (BEGIN in orig_pre and END in orig_pre)

    if action == "status":
        print(f"皮肤补丁状态: {'已安装' if has_theme else '未安装'}")
        print(f"表情包缩小补丁: {'已保留' if has_sticker else '未安装'}")
        return archive

    new_pre = patch_preload(orig_pre, installing=(action == "install"), inject_js=inject_js)
    if has_sticker and STICKER_MARKER not in new_pre:
        raise ValueError("安全检查失败：表情包补丁标记意外丢失，已中止！")
    if new_pre == orig_pre:
        return archive

    start = int(pre["offset"])
    stop = start + pre["size"]
    delta = len(new_pre) - (stop - start)
    new_payload = payload[:start] + new_pre + payload[stop:]

    for entry in walk_entries(files):
        e_start = int(entry["offset"])
        e_stop = e_start + entry["size"]
        if e_start >= stop:
            entry["offset"] = str(e_start + delta)
        elif e_start < stop and e_stop > start and entry is not pre:
            raise ValueError("ASAR 条目区间重叠")

    if "integrity" in pre:
        info = pre["integrity"]
        block = info["blockSize"]
        if info.get("algorithm") != "SHA256" or block <= 0:
            raise ValueError("未知的 ASAR integrity 算法")
        info["hash"] = sha256_hex(new_pre)
        info["blocks"] = [sha256_hex(new_pre[i : i + block]) for i in range(0, len(new_pre), block)]
    pre["size"] = len(new_pre)

    header = json.dumps(tree, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    pad = (len(header) + 3) & ~3
    return struct.pack("<4I", 4, pad + 8, pad + 4, len(header)) + header + bytes(pad - len(header)) + new_payload


def main():
    action = sys.argv[1].lower() if len(sys.argv) > 1 else "install"
    explicit = sys.argv[2] if len(sys.argv) > 2 else None
    if action not in ("install", "uninstall", "status", "dry-run"):
        explicit = sys.argv[1]
        action = "install"

    target = find_asar(explicit)
    print(f"目标客户端：{target}")
    before = target.read_bytes()

    if action == "status":
        transform_asar(before, "status")
        return

    inject_js = b""
    if action in ("install", "dry-run"):
        assets = load_assets()
        inject_js = build_inject_js(assets)
        print(f"三皮肤独立切换注入包已就绪（✦ 星轨 + ☀ 金色黄昏 + 🌊 海盐信笺）：{len(inject_js) / 1024:.1f} KB")

    if action == "dry-run":
        installed = transform_asar(before, "install", inject_js=inject_js)
        reinstalled = transform_asar(installed, "install", inject_js=inject_js)
        assert reinstalled == installed, "重复安装非幂等！"
        restored = transform_asar(installed, "uninstall")
        orig_clean = transform_asar(before, "uninstall")
        assert restored == orig_clean, "卸载后未能逐字节还原干净 app.asar！"
        print("DRY-RUN 全部校验通过：")
        print(f"  - 安装后总体积: {len(installed) / 1024:.1f} KB")
        print("  - 幂等性校验: PASS")
        print("  - 已有补丁保留: PASS")
        print("  - 卸载 100% 逐字节无损还原: PASS")
        return

    after = transform_asar(before, action, inject_js=inject_js)
    if before == after:
        print("已是目标状态，无需重复写入。")
        return

    backup = target.with_suffix(".asar.hakimi-bak")
    if action == "install" and (not backup.exists() or (BEGIN not in before and STICKER_MARKER not in before)):
        backup.write_bytes(before)
        print(f"已自动备份当前版本原版到：{backup}")

    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        tmp.write_bytes(after)
        if tmp.read_bytes() != after or transform_asar(after, action, inject_js=inject_js) != after:
            raise ValueError("写入校验失败，已中止")
        os.replace(tmp, target)
    finally:
        tmp.unlink(missing_ok=True)

    if action == "install":
        print("✨ 四态主题切换（✦ 星轨皮肤 / ☀ 金色黄昏[暖夜·白昼] / 🌊 海盐信笺 / ✧ 原版）安装完成！重新打开 Antigravity 即可生效。")
    else:
        print("✨ 已 100% 无损卸载皮肤！重新打开 Antigravity 即可恢复原版。")


if __name__ == "__main__":
    try:
        main()
    except PermissionError as e:
        sys.exit(f"写入失败（文件被占用）：请先完全退出 Antigravity（含右下角托盘图标）后再运行！\n详情：{e}")
    except Exception as e:
        sys.exit(f"操作未执行：{e}")
