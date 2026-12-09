"""Golden Hour (金色黄昏) animated SVG stage & isolated dual-mode CSS for Antigravity Desktop.

Adapted from qq13113013831-web/claudecode-golden-hour (MIT):
- 100% isolated under #hakimi-stage-golden & html.hakimi-skin-golden (zero collision with Star-Orbit)
- Deterministic Day (🌤 白昼) & Night (🌙 暖夜) variants controlled by root classes
- Responsive left/right anchored composition + live corner-daisy gold double frame
- Zero third-party dependencies (Python standard library only)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
GOLDEN_ART_PATH = SCRIPT_DIR / "assets" / "golden_hour_art.json"

STAR_PATH = "M0 -11 C1 -3 3 -1 11 0 C3 1 1 3 0 11 C-1 3 -3 1 -11 0 C-3 -1 -1 -3 0 -11 Z"


def _r1(n: float) -> str:
    v = round(n * 10.0) / 10.0
    if v == int(v):
        return str(int(v))
    return f"{v:.1f}"


def _rot(x: float, y: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def _dots(points: list[tuple[float, float, float]]) -> str:
    out = []
    for x, y, r in points:
        out.append(
            f"M{_r1(x - r)} {_r1(y)}"
            f"a{_r1(r)} {_r1(r)} 0 1 0 {_r1(2 * r)} 0"
            f"a{_r1(r)} {_r1(r)} 0 1 0 {_r1(-2 * r)} 0"
        )
    return "".join(out)


def _ell(cx: float, cy: float, rx: float, ry: float, deg: float) -> str:
    ux, uy = _rot(rx, 0.0, deg)
    return (
        f"M{_r1(cx - ux)} {_r1(cy - uy)}"
        f"a{_r1(rx)} {_r1(ry)} {_r1(deg)} 1 0 {_r1(2 * ux)} {_r1(2 * uy)}"
        f"a{_r1(rx)} {_r1(ry)} {_r1(deg)} 1 0 {_r1(-2 * ux)} {_r1(-2 * uy)}"
    )


def _pt(x: float, y: float, deg: float, ox: float = 0.0, oy: float = 0.0) -> str:
    a, b = _rot(x, y, deg)
    return f"{_r1(a + ox)} {_r1(b + oy)}"


def _corner_daisy_symbol(r: float = 12.0) -> str:
    petals = []
    for i in range(8):
        px, py = _rot(0.0, -r * 0.55, i * 45.0)
        petals.append(_ell(16.0 + px, 16.0 + py, r * 0.2, r * 0.45, i * 45.0))
    return (
        f'<g class="gh-cdaisy">'
        f'<path class="gh-cdaisy-p" d="{"".join(petals)}"/>'
        f'<circle class="gh-cdaisy-c" cx="16" cy="16" r="{_r1(r * 0.25)}"/>'
        f"</g>"
    )


def _sunflower_line(r: float) -> str:
    def petal(a: float, b: float, c: float, d: float, deg: float) -> str:
        return (
            f"M{_pt(0, -a, deg)} "
            f"Q{_pt(b, -c, deg)} {_pt(0, -d, deg)} "
            f"Q{_pt(-b, -c, deg)} {_pt(0, -a, deg)} Z"
        )

    front = "".join(petal(r * 0.42, r * 0.13, r * 0.72, r, i * 22.5) for i in range(16))
    back = "".join(petal(r * 0.4, r * 0.1, r * 0.6, r * 0.78, i * 22.5 + 11.25) for i in range(16))
    seeds: list[tuple[float, float, float]] = []
    for ring in range(1, 4):
        n = ring * 7
        for i in range(n):
            sx, sy = _rot(0.0, -round(ring * r * 0.11 * 10) / 10, round((360.0 / n) * i + ring * 9, 1))
            seeds.append((sx, sy, 1.6))
    return (
        f'<g class="gh-sunflower">'
        f'<path d="{front}"/>'
        f'<path class="gh-back" d="{back}"/>'
        f'<circle r="{_r1(r * 0.38)}" class="gh-core"/>'
        f'<g class="gh-seeds"><path d="{_dots(seeds)}"/></g>'
        f"</g>"
    )


def _halo(cx: float, cy: float) -> str:
    rays = "".join(
        f"M{_pt(0, -(205 if i % 3 == 0 else 215), i * 5)} "
        f"L{_pt(0, -(290 if i % 3 == 0 else 245), i * 5)}"
        for i in range(72)
    )
    ring_pts = [(*_rot(0.0, -185.0, i * 15.0 + 7.5), 3.0) for i in range(24)]
    return (
        f'<g transform="translate({_r1(cx)} {_r1(cy)})">'
        f'<circle r="150" class="gh-sundisc"/>'
        f'<g class="gh-halo-spin">'
        f'<g class="gh-rays"><path d="{rays}"/></g>'
        f'<circle r="185" class="gh-ring"/>'
        f'<circle r="198" class="gh-ring gh-thin"/>'
        f'<circle r="232" class="gh-ring gh-thin gh-dash"/>'
        f'<g class="gh-ringdots"><path d="{_dots(ring_pts)}"/></g>'
        f"</g>"
        f'<g class="gh-flower-spin">{_sunflower_line(118)}</g>'
        f"</g>"
    )


def _cloud(x: float, y: float, s: float) -> str:
    puffs = [
        (-0.9, 0.1, 0.42),
        (-0.45, -0.18, 0.55),
        (0.1, -0.3, 0.66),
        (0.62, -0.12, 0.5),
        (1.0, 0.1, 0.36),
    ]

    def shape(grad_id: str) -> str:
        circles = "".join(
            f'<circle cx="{_r1(x + dx * s)}" cy="{_r1(y + dy * s)}" r="{_r1(r * s)}" fill="url(#{grad_id})"/>'
            for dx, dy, r in puffs
        )
        return circles + (
            f'<ellipse cx="{_r1(x)}" cy="{_r1(y + 0.2 * s)}" '
            f'rx="{_r1(1.25 * s)}" ry="{_r1(0.27 * s)}" fill="url(#{grad_id})"/>'
        )

    return (
        f"<g>"
        f'<g class="gh-cloudshade" transform="translate({_r1(s * 0.06)} {_r1(s * 0.1)})">{shape("gh-cs")}</g>'
        f'<g class="gh-cloud">{shape("gh-cg")}</g>'
        f"</g>"
    )


def _day_teatime_halo_svg() -> str:
    """Pure parametric Daylight golden sun halo behind the wreath and tea-holding Xiaoke."""
    cx, cy = 380.0, 380.0
    r_in, r_dots, r_out = 288.5, 307.0, 324.5
    rays = []
    for i in range(72):
        ang = math.radians(i * 5.0)
        r0 = 332.0
        r1 = 414.0 if i % 3 == 0 else 372.0
        x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        rays.append(f"M{_r1(x0)} {_r1(y0)}L{_r1(x1)} {_r1(y1)}")
    dots = []
    for i in range(60):
        ang = math.radians(i * 6.0)
        dx = cx + r_dots * math.cos(ang)
        dy = cy + r_dots * math.sin(ang)
        dots.append(
            f"M{_r1(dx)} {_r1(dy - 2.5)}L{_r1(dx + 2.5)} {_r1(dy)}"
            f"L{_r1(dx)} {_r1(dy + 2.5)}L{_r1(dx - 2.5)} {_r1(dy)}Z"
        )
    return (
        "<defs>"
        f'  <radialGradient id="gh-day-teatime-halo" cx="{_r1(cx)}" cy="{_r1(cy)}" r="430" gradientUnits="userSpaceOnUse">'
        '    <stop offset="0%" stop-color="#f3be90" stop-opacity="0.72"/>'
        '    <stop offset="56%" stop-color="#f5cba3" stop-opacity="0.52"/>'
        '    <stop offset="76%" stop-color="#f6d8b8" stop-opacity="0.26"/>'
        '    <stop offset="100%" stop-color="#f7efe3" stop-opacity="0"/>'
        "  </radialGradient>"
        "</defs>"
        f'<circle cx="{_r1(cx)}" cy="{_r1(cy)}" r="430" fill="url(#gh-day-teatime-halo)"/>'
        f'<circle cx="{_r1(cx)}" cy="{_r1(cy)}" r="{r_in}" fill="none" stroke="#d5a35a" stroke-width="3.0" opacity="0.88"/>'
        f'<circle cx="{_r1(cx)}" cy="{_r1(cy)}" r="{r_out}" fill="none" stroke="#dcb475" stroke-width="1.4" opacity="0.72"/>'
        '<g class="gh-day-halo-spin">'
        f'  <path fill="#d8a85e" opacity="0.86" d="{"".join(dots)}"/>'
        f'  <path stroke="#dcb475" stroke-width="1.4" stroke-linecap="round" fill="none" opacity="0.72" d="{"".join(rays)}"/>'
        "</g>"
    )


def _day_desk_steam_svg() -> str:
    """Delicate curling rising steam above the pure-vector Daylight teacup (325x271 space)."""
    steam_specs = [
        ("M126 10 C120 -6 133 -20 126 -36 C122 -44 130 -50 127 -56", 4.8, -0.7, 2.0, 0.42, "gh-tea-steam-a"),
        ("M142 8 C149 -9 135 -24 143 -41 C148 -50 140 -54 143 -58", 5.4, -2.5, 2.2, 0.46, ""),
        ("M158 11 C152 -4 164 -18 157 -33 C153 -41 160 -47 158 -52", 5.8, -4.1, 1.9, 0.38, "gh-tea-steam-c"),
    ]
    markup = "".join(
        f'<g class="gh-tea-steam {cls}" style="animation-duration:{dur}s;animation-delay:{delay}s">'
        f'  <path d="{d}" fill="none" stroke="#fff8ec" stroke-width="{_r1(sw + 1.2)}" stroke-linecap="round" opacity="{_r1(op + 0.18)}"/>'
        f'  <path d="{d}" fill="none" stroke="#d8b288" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'
        "</g>"
        for d, dur, delay, sw, op, cls in steam_specs
    )
    return f'<g class="gh-tea-steam-group">{markup}</g>'


def load_golden_art() -> dict:
    if not GOLDEN_ART_PATH.is_file():
        raise FileNotFoundError(f"缺少金色黄昏矢量素材：{GOLDEN_ART_PATH}")
    return json.loads(GOLDEN_ART_PATH.read_text(encoding="utf-8"))


def build_golden_stage_html(art: dict | None = None) -> str:
    """Build the isolated, responsive Golden Hour HTML/SVG stage layers."""
    if art is None:
        art = load_golden_art()

    # Deterministic starfield matching original scene.js PRNG
    seed = 20261115

    def rnd() -> float:
        nonlocal seed
        seed = (seed * 16807) % 2147483647
        return seed / 2147483647.0

    twinkle_groups: list[list[tuple[float, float, float]]] = [[], [], [], []]
    still_groups: list[list[tuple[float, float, float]]] = [[], [], []]
    for i in range(140):
        x = round((250.0 + rnd() * 1350.0) * 10) / 10
        y = round((50.0 + rnd() * 720.0) * 10) / 10
        r = round(((2.8 + rnd() * 0.8) if i % 12 == 5 else (1.1 + rnd() * 1.8)) * 10) / 10
        if i % 4 == 0:
            twinkle_groups[min(3, int(rnd() * 4))].append((x, y, r))
        else:
            still_groups[i % 3].append((x, y, r))

    live_stars = "".join(
        f'<path class="gh-star" d="{_dots(g)}" style="animation-delay:-{k}s"/>'
        for k, g in enumerate(twinkle_groups)
    )
    still_stars = "".join(
        f'<path class="gh-sd gh-s{k}" d="{_dots(g)}"/>'
        for k, g in enumerate(still_groups)
    )

    petals_spec = [
        (1250, 0, 1.0), (1340, 4, 0.8), (1450, 8, 1.2), (1530, 2, 0.9), (1180, 11, 0.7),
        (1400, 14, 1.1), (1110, 6, 0.8), (1570, 17, 1.0), (1300, 19, 0.6),
        (1000, 9, 0.9), (1490, 12.5, 0.75), (1220, 16, 1.1),
    ]
    petals = "".join(
        f'<g class="gh-fall" style="animation-delay:-{d}s;animation-duration:{18 + (i % 4) * 3}s">'
        f'<g transform="translate({x} 30) scale({_r1(s * 1.3)})">'
        f'<path class="gh-petal gh-p{i % 3}" d="M0 0 C6 -12 18 -12 22 0 C18 12 6 12 0 0 Z" style="animation-delay:-{_r1(d * 0.7)}s"/>'
        f"</g></g>"
        for i, (x, d, s) in enumerate(petals_spec)
    )

    sparkles_spec = [
        (1170, 110, 0, 1.0), (1250, 380, 1.2, 0.8), (1555, 420, 2.1, 1.0), (1470, 470, 0.6, 0.7), (1090, 260, 2.8, 0.8),
        (300, 416, 1.6, 1.1), (472, 240, 0.4, 0.9), (352, 528, 2.4, 0.85), (620, 520, 1.0, 0.7), (420, 130, 3.0, 0.8), (760, 330, 1.9, 0.75),
    ]
    sparkles = "".join(
        f'<g transform="translate({x} {y}) scale({s})">'
        f'<path class="gh-spark" d="{STAR_PATH}" style="animation-delay:-{d}s"/>'
        f"</g>"
        for x, y, d, s in sparkles_spec
    )

    motes_spec = [
        (1230, 900, 2.6, 0, 9), (1300, 820, 2.0, 3.5, 11), (1560, 860, 2.4, 1.2, 10), (1520, 700, 1.8, 6, 8),
        (1260, 650, 2.0, 7.5, 12), (1580, 560, 1.6, 2.2, 9), (1350, 960, 2.2, 5, 10), (1450, 920, 1.8, 8.4, 9),
    ]
    motes = "".join(
        f'<circle class="gh-mote" cx="{x}" cy="{y}" r="{r}" style="animation-delay:-{d}s;animation-duration:{t}s"/>'
        for x, y, r, d, t in motes_spec
    )

    arch_stars_spec = [
        (1230, 470, 1.6), (1330, 300, 1.2), (1540, 380, 1.8), (1475, 315, 1.1), (1225, 600, 1.2), (1535, 540, 1.4),
    ]
    arch_stars = "".join(
        f'<circle class="gh-astar" cx="{x}" cy="{y}" r="{r}" style="animation-delay:-{_r1((i * 1.3) % 5)}s"/>'
        for i, (x, y, r) in enumerate(arch_stars_spec)
    )

    # Layer 1: Full-stage Ambient Sky (cropped cleanly to x=240..1600, y=34..1000)
    sky_svg = (
        '<svg class="gh-sky-svg" xmlns="http://www.w3.org/2000/svg" viewBox="240 34 1360 966" preserveAspectRatio="xMidYMid slice">'
        "<defs>"
        '  <radialGradient id="gh-sun" cx="1350" cy="420" r="680" gradientUnits="userSpaceOnUse">'
        '    <stop offset="0" class="gh-sun0"/><stop offset=".4" class="gh-sun1" stop-opacity=".45"/><stop offset="1" class="gh-sun2" stop-opacity="0"/>'
        "  </radialGradient>"
        '  <linearGradient id="gh-edge" x1="0" y1="0" x2="0" y2="1">'
        '    <stop offset="0" class="gh-sun1" stop-opacity=".18"/><stop offset=".35" class="gh-sun2" stop-opacity="0"/>'
        "  </linearGradient>"
        '  <radialGradient id="gh-cg"><stop offset=".78" class="gh-cl0"/><stop offset="1" class="gh-cl0" stop-opacity="0"/></radialGradient>'
        '  <radialGradient id="gh-cs"><stop offset=".78" class="gh-cs0"/><stop offset="1" class="gh-cs0" stop-opacity="0"/></radialGradient>'
        '  <linearGradient id="gh-mtail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="150" y2="0">'
        '    <stop offset="0" stop-color="#fff3dc" stop-opacity=".95"/><stop offset=".25" stop-color="#f2c47a" stop-opacity=".6"/><stop offset="1" stop-color="#e9b44c" stop-opacity="0"/>'
        "  </linearGradient>"
        '  <pattern id="gh-dots" width="96" height="96" patternUnits="userSpaceOnUse">'
        '    <g class="gh-dots" transform="translate(24 24)"><ellipse rx="2" ry="5.5"/><ellipse rx="2" ry="5.5" transform="rotate(60)"/><ellipse rx="2" ry="5.5" transform="rotate(120)"/></g>'
        '    <g class="gh-dots" transform="translate(72 72)"><ellipse rx="2" ry="5.5"/><ellipse rx="2" ry="5.5" transform="rotate(60)"/><ellipse rx="2" ry="5.5" transform="rotate(120)"/></g>'
        "  </pattern>"
        '  <radialGradient id="gh-vig" cx="920" cy="510" r="880" gradientUnits="userSpaceOnUse">'
        '    <stop offset=".55" class="gh-vig0" stop-opacity="0"/><stop offset="1" class="gh-vig0" stop-opacity=".55"/>'
        "  </radialGradient>"
        "</defs>"
        '<rect class="gh-base" x="240" y="34" width="1360" height="966"/>'
        '<rect x="240" y="34" width="1360" height="966" fill="url(#gh-edge)"/>'
        '<rect x="240" y="34" width="1360" height="966" fill="url(#gh-sun)"/>'
        '<rect x="240" y="34" width="1360" height="966" fill="url(#gh-dots)"/>'
        '<rect x="240" y="34" width="1360" height="966" fill="url(#gh-vig)"/>'
        f"{still_stars}"
        f'<g class="gh-watermark" transform="translate(920 520)"><g class="gh-flower-spin">{_sunflower_line(295)}</g></g>'
        f"{live_stars}"
        '<g class="gh-meteors">'
        '  <g transform="translate(1120 110) rotate(-24)"><g class="gh-meteor"><path d="M0 -1.4 L150 0 L0 1.4 Z" fill="url(#gh-mtail)"/><circle class="gh-mhead" r="2.4"/></g></g>'
        '  <g transform="translate(820 70) rotate(-30) scale(.8)"><g class="gh-meteor gh-m2"><path d="M0 -1.4 L150 0 L0 1.4 Z" fill="url(#gh-mtail)"/><circle class="gh-mhead" r="2.4"/></g></g>'
        "</g>"
        f'<g class="gh-clouds-a">{_cloud(1150, 150, 60)}{_cloud(930, 260, 44)}</g>'
        f'<g class="gh-clouds-b">{_cloud(1010, 90, 40)}</g>'
        f"{petals}"
        f"{sparkles}"
        "</svg>"
    )

    # Layer 2A: Top-left swaying pendant (Night: crescent moon pendant; Day: bow-daisy wind charm)
    pendant_svg = (
        '<svg class="gh-left-pendant-svg gh-night-only" xmlns="http://www.w3.org/2000/svg" viewBox="308 32 138 228" overflow="visible">'
        '<g class="gh-hang2">'
        f'  <g transform="translate(320 34) scale(0.86)">{art["pendant"]["svg"]}</g>'
        "</g>"
        "</svg>"
    )
    day_charm_svg = (
        '<svg class="gh-left-charm-svg gh-day-only" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 290 220" overflow="visible">'
        f'<g class="gh-hang-day">{art["charm"]["svg"]}</g>'
        "</svg>"
    )

    # Layer 2B: Bottom-left stacked books + candle (Night) OR Afternoon-tea books + teacup + steam (Day)
    desk_svg = (
        '<svg class="gh-left-desk-svg gh-night-only" xmlns="http://www.w3.org/2000/svg" viewBox="244 548 272 396" overflow="visible">'
        "<defs>"
        '  <radialGradient id="gh-glow"><stop offset="0" class="gh-glow0" stop-opacity=".55"/><stop offset="1" class="gh-glow0" stop-opacity="0"/></radialGradient>'
        '  <radialGradient id="gh-glow2"><stop offset="0" stop-color="#ffd08a" stop-opacity=".6"/><stop offset="1" stop-color="#ffb060" stop-opacity="0"/></radialGradient>'
        "</defs>"
        '<g>'
        '  <circle class="gh-glow" cx="425" cy="642" r="82" fill="url(#gh-glow)"/>'
        '  <circle class="gh-flick" cx="425" cy="630" r="44" fill="url(#gh-glow2)"/>'
        "</g>"
        f'<g transform="translate(264 734)">{art["books"]["svg"]}</g>'
        f'<g transform="translate(362 632) scale(0.9)">{art["candle"]["svg"]}</g>'
        "</svg>"
    )
    day_desk_svg = (
        '<svg class="gh-left-desk-svg gh-day-desk-svg gh-day-only" xmlns="http://www.w3.org/2000/svg" viewBox="0 -56 325 327" overflow="visible">'
        "<defs>"
        '  <radialGradient id="gh-day-tea-aura"><stop offset="0" stop-color="#ffdfa6" stop-opacity=".34"/><stop offset="55%" stop-color="#f7c888" stop-opacity=".12"/><stop offset="100%" stop-color="#f7c888" stop-opacity="0"/></radialGradient>'
        "</defs>"
        '<circle class="gh-tea-aura" cx="142" cy="40" r="88" fill="url(#gh-day-tea-aura)"/>'
        f'<g>{art["day_desk"]["svg"]}</g>'
        f"{_day_desk_steam_svg()}"
        "</svg>"
    )

    # Layer 3A: Top-right swaying star-moon tassel charm (Night only; Day top-right stays clean)
    charm_svg = (
        '<svg class="gh-right-charm-svg gh-night-only" xmlns="http://www.w3.org/2000/svg" viewBox="1322 34 236 196" overflow="visible">'
        f'<g class="gh-hang"><g transform="translate(1335 36) scale(0.7)">{art["charm"]["svg"]}</g></g>'
        "</svg>"
    )

    # Layer 3B: Bottom-right arch window + lookback Xiaoke (Night) OR Pure-vector sun halo + olive wreath + teatime Xiaoke (Day)
    hero_svg = (
        '<svg class="gh-right-hero-svg gh-night-only" xmlns="http://www.w3.org/2000/svg" viewBox="1088 215 516 785" overflow="visible">'
        '<path class="gh-arch" d="M1187 1010 L1187 445 A205 205 0 0 1 1597 445 L1597 1010 Z"/>'
        '<path class="gh-archline" d="M1167 1010 L1167 445 A225 225 0 0 1 1617 445 L1617 1010"/>'
        '<path class="gh-moon" d="M1255 304 a34 34 0 1 0 40 44 a27 27 0 1 1 -40 -44 Z"/>'
        f'<g class="gh-archstars" transform="translate(12 0)">{arch_stars}</g>'
        f"{_halo(1392, 532)}"
        '<g class="gh-bodysway"><g class="gh-breath">'
        f'<g transform="translate(1151 340) scale(1.02)">{art["lookback"]["svg"]}'
        f'  <g transform="translate(323 63)"><path class="gh-fglint" d="{STAR_PATH}"/></g>'
        f'  <g transform="translate(356 140) scale(.6)"><path class="gh-fglint" d="{STAR_PATH}" style="animation-delay:-2.7s"/></g>'
        f'  <g transform="translate(291 186) scale(.7)"><path class="gh-fglint" d="{STAR_PATH}" style="animation-delay:-4.4s"/></g>'
        "</g></g></g>"
        f"{motes}"
        "</svg>"
    )
    day_motes_spec = [
        (170, 860, 2.4, 0.0, 9.0),
        (245, 760, 1.9, 3.2, 11.0),
        (520, 820, 2.2, 1.4, 10.0),
        (485, 650, 1.7, 5.8, 8.5),
        (210, 620, 1.8, 7.1, 12.0),
        (560, 560, 1.6, 2.4, 9.5),
    ]
    day_motes = "".join(
        f'<circle class="gh-mote" cx="{x}" cy="{y}" r="{r}" style="animation-delay:-{d}s;animation-duration:{t}s"/>'
        for x, y, r, d, t in day_motes_spec
    )
    day_hero_svg = (
        '<svg class="gh-right-hero-svg gh-day-hero-svg gh-day-only" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 714 956" overflow="visible">'
        f"{_day_teatime_halo_svg()}"
        f'<g class="gh-day-wreath">{art["day_wreath"]["svg"]}</g>'
        '<g class="gh-bodysway-day"><g class="gh-breath-day">'
        f'{art["teatime"]["svg"]}'
        f'  <g transform="translate(468 225) scale(.82)"><path class="gh-fglint" d="{STAR_PATH}"/></g>'
        f'  <g transform="translate(312 650) scale(.62)"><path class="gh-fglint" d="{STAR_PATH}" style="animation-delay:-2.4s"/></g>'
        f'  <g transform="translate(490 560) scale(.68)"><path class="gh-fglint" d="{STAR_PATH}" style="animation-delay:-4.3s"/></g>'
        "</g></g>"
        f"{day_motes}"
        "</svg>"
    )

    # Layer 4: Responsive Golden Double Border + 4 Corner Daisies
    daisy_inner = _corner_daisy_symbol(11.5)
    frame_svg = (
        '<svg class="gh-frame-svg" xmlns="http://www.w3.org/2000/svg">'
        '<rect class="gh-frame" x="12" y="12" width="calc(100% - 24px)" height="calc(100% - 24px)" rx="10"/>'
        '<rect class="gh-frame gh-in" x="19" y="19" width="calc(100% - 38px)" height="calc(100% - 38px)" rx="7"/>'
        "</svg>"
    )
    corner_daisies = "".join(
        f'<svg class="gh-cdaisy-corner gh-cd-{pos}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">{daisy_inner}</svg>'
        for pos in ("tl", "tr", "bl", "br")
    )

    return (
        sky_svg
        + '<div class="gh-props-layer">'
        + pendant_svg
        + day_charm_svg
        + desk_svg
        + day_desk_svg
        + charm_svg
        + hero_svg
        + day_hero_svg
        + "</div>"
        + '<div class="gh-reading-veil"></div>'
        + frame_svg
        + corner_daisies
    )


def build_golden_css() -> str:
    """Strictly isolated Golden Hour CSS (Night & Day variants + Antigravity UI surfaces)."""
    return """
/* ==========================================================================
   Golden Hour Theme (金色黄昏) — 100% Isolated from Star-Orbit
   ========================================================================== */
#hakimi-stage-golden {
  position: absolute;
  inset: 0;
  display: none;
  pointer-events: none;
  overflow: hidden;
}
html.hakimi-skin-golden #hakimi-stage-golden {
  display: block;
}

html.hakimi-skin-golden.hakimi-golden-dark #hakimi-theme-stage {
  background: #1d1613 !important;
  background-color: #1d1613 !important;
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-theme-stage {
  background: var(--gh-day-bg, #f7efe3) !important;
  background-color: var(--gh-day-bg, #f7efe3) !important;
}

/* Stage layers */
#hakimi-stage-golden .gh-sky-svg,
#hakimi-stage-golden .gh-frame-svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  display: block;
}
#hakimi-stage-golden .gh-sky-svg { z-index: 1; }
#hakimi-stage-golden .gh-props-layer {
  position: absolute;
  inset: 0;
  z-index: 2;
  pointer-events: none;
}
#hakimi-stage-golden .gh-left-pendant-svg {
  position: absolute;
  left: 2.2cqw;
  top: 0;
  height: min(23cqh, 15.5cqw);
  width: auto;
  display: block;
}
#hakimi-stage-golden .gh-left-charm-svg {
  position: absolute;
  left: 2.4cqw;
  top: 8px;
  height: min(19.5cqh, 13.5cqw);
  width: auto;
  display: block;
  z-index: 3;
}
#hakimi-stage-golden .gh-left-desk-svg {
  position: absolute;
  left: 1.0cqw;
  bottom: 0.8cqh;
  height: min(39cqh, 24cqw);
  width: auto;
  display: block;
  pointer-events: none;
}
#hakimi-stage-golden .gh-day-desk-svg {
  left: 1.2cqw;
  bottom: 0.6cqh;
  height: min(33cqh, 22cqw);
}
#hakimi-stage-golden .gh-right-charm-svg {
  position: absolute;
  right: 1.8cqw;
  top: 0;
  height: min(20cqh, 14cqw);
  width: auto;
  display: block;
  z-index: 3;
}
#hakimi-stage-golden .gh-right-hero-svg {
  position: absolute;
  right: 0;
  bottom: 0;
  height: min(82cqh, 58cqw);
  width: auto;
  display: block;
  z-index: 2;
}
#hakimi-stage-golden .gh-day-hero-svg {
  right: 0.8cqw;
  bottom: 0;
  height: min(86cqh, 60cqw);
}
#hakimi-stage-golden .gh-reading-veil {
  position: absolute;
  left: 50%;
  top: 16px;
  bottom: 16px;
  width: min(850px, 66cqw);
  transform: translateX(-50%);
  z-index: 3;
  pointer-events: none;
  -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
  mask-image: linear-gradient(180deg, transparent 0%, #000 5%, #000 94%, transparent 100%);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-reading-veil {
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(28, 21, 17, 0.28) 12%,
    rgba(28, 21, 17, 0.40) 50%,
    rgba(28, 21, 17, 0.28) 88%,
    transparent 100%
  );
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-stage-golden .gh-reading-veil {
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(247, 239, 227, 0.36) 12%,
    rgba(247, 239, 227, 0.50) 50%,
    rgba(247, 239, 227, 0.36) 88%,
    transparent 100%
  );
}
#hakimi-stage-golden .gh-frame-svg { z-index: 4; }
#hakimi-stage-golden .gh-cdaisy-corner {
  position: absolute;
  width: 32px;
  height: 32px;
  z-index: 5;
  pointer-events: none;
  display: block;
}
#hakimi-stage-golden .gh-cd-tl { top: 0; left: 0; }
#hakimi-stage-golden .gh-cd-tr { top: 0; right: 0; }
#hakimi-stage-golden .gh-cd-bl { bottom: 0; left: 0; }
#hakimi-stage-golden .gh-cd-br { bottom: 0; right: 0; }

/* Golden Hour SVG Palette — Daylight Defaults */
html.hakimi-skin-golden.hakimi-golden-light #hakimi-stage-golden .gh-night-only { display: none; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-day-only { display: none; }
#hakimi-stage-golden .gh-base { fill: #f7efe3; }
#hakimi-stage-golden .gh-sun0 { stop-color: #ffd79a; }
#hakimi-stage-golden .gh-sun1 { stop-color: #f6a56a; }
#hakimi-stage-golden .gh-sun2 { stop-color: #f7efe3; }
#hakimi-stage-golden .gh-sundisc { fill: #ffe2b0; opacity: .55; }
#hakimi-stage-golden .gh-cloud { opacity: .92; }
#hakimi-stage-golden .gh-cl0 { stop-color: #fff8ee; }
#hakimi-stage-golden .gh-cloudshade { opacity: .6; }
#hakimi-stage-golden .gh-cs0 { stop-color: #f3c29a; }
#hakimi-stage-golden .gh-rays path { fill: none; stroke: #d39a40; stroke-width: 1.3; opacity: .52; }
#hakimi-stage-golden .gh-ring { fill: none; stroke: #cf9638; stroke-width: 2.3; opacity: .78; }
#hakimi-stage-golden .gh-ring.gh-thin { stroke-width: 1; opacity: .52; }
#hakimi-stage-golden .gh-ring.gh-dash { stroke-dasharray: 2 8; stroke-width: 2; }
#hakimi-stage-golden .gh-ringdots path { fill: #cf9638; opacity: .82; }
#hakimi-stage-golden .gh-sunflower path { fill: none; stroke: #d9813f; stroke-width: 1.4; opacity: .55; }
#hakimi-stage-golden .gh-sunflower path.gh-back { opacity: .35; }
#hakimi-stage-golden .gh-sunflower .gh-core { fill: none; stroke: #b8702e; stroke-width: 1.4; opacity: .5; }
#hakimi-stage-golden .gh-sunflower .gh-seeds path { fill: #b8702e; opacity: .45; stroke: none; }
#hakimi-stage-golden .gh-petal.gh-p0 { fill: #f08a4b; }
#hakimi-stage-golden .gh-petal.gh-p1 { fill: #f7a467; }
#hakimi-stage-golden .gh-petal.gh-p2 { fill: #e9b44c; }
#hakimi-stage-golden .gh-spark { fill: #e3a93c; }
#hakimi-stage-golden .gh-star { fill: #ffe8b8; opacity: 0; }
#hakimi-stage-golden .gh-sd { fill: #f6dfc7; opacity: 0; }
#hakimi-stage-golden .gh-arch { fill: url(#gh-arch-day); }
#hakimi-stage-golden .gh-archline { fill: none; stroke: #e08242; stroke-width: 2.8; opacity: .74; }
#hakimi-stage-golden .gh-archline-in { fill: none; stroke: #d39a40; stroke-width: 1.4; opacity: .58; }
#hakimi-stage-golden .gh-astar { fill: #f6dfc7; animation: gh-twinkle 5s ease-in-out infinite; }
#hakimi-stage-golden .gh-moon { fill: #f6dfc7; opacity: .9; }
#hakimi-stage-golden .gh-sun-pendant-spin { animation: gh-spin 120s linear infinite; }
#hakimi-stage-golden .gh-glow0 { stop-color: #ffb060; }
#hakimi-stage-golden .gh-meteors { display: none; }
#hakimi-stage-golden .gh-mhead { fill: #fff3dc; }
#hakimi-stage-golden .gh-dots { fill: #d39a40; opacity: .16; }
#hakimi-stage-golden .gh-watermark .gh-sunflower path { stroke: #d39a40; opacity: .13; stroke-width: 1.6; }
#hakimi-stage-golden .gh-watermark .gh-sunflower path.gh-back { opacity: .08; }
#hakimi-stage-golden .gh-watermark .gh-sunflower .gh-core { stroke: #d39a40; opacity: .10; }
#hakimi-stage-golden .gh-watermark .gh-sunflower .gh-seeds path { fill: #d39a40; opacity: .10; }
#hakimi-stage-golden .gh-vig0 { stop-color: #b98a5c; }
#hakimi-stage-golden .gh-frame { fill: none; stroke: #cf9638; stroke-width: 1.5; opacity: .60; }
#hakimi-stage-golden .gh-frame.gh-in { stroke-width: .8; opacity: .40; }
#hakimi-stage-golden .gh-cdaisy-p { fill: #fbf1e2; }
#hakimi-stage-golden .gh-cdaisy-c { fill: #e0773e; }

/* Golden Hour SVG Palette — Warm Night Overrides */
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-base { fill: #1d1613; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sun0 { stop-color: #a0581a; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sun1 { stop-color: #4e2e14; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sun2 { stop-color: #1d1613; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sundisc { fill: #d9792e; opacity: .34; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-cloud { opacity: .70; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-cl0 { stop-color: #33251f; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-cloudshade { opacity: .40; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-cs0 { stop-color: #6e3a22; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-rays path { stroke: #e9b44c; opacity: .42; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-ring { stroke: #e9b44c; opacity: .80; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-ring.gh-thin { opacity: .50; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-ringdots path { fill: #e9b44c; opacity: .80; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sunflower path { stroke: #f0a050; opacity: .45; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sunflower .gh-core { stroke: #e9b44c; opacity: .40; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sunflower .gh-seeds path { fill: #e9b44c; opacity: .40; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-star { animation: gh-twinkle 4s ease-in-out infinite; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sd.gh-s0 { opacity: .70; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sd.gh-s1 { opacity: .92; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-sd.gh-s2 { opacity: .45; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-arch { fill: #2a1d18; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-archline { stroke: #c9612d; opacity: .80; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-glow0 { stop-color: #ff9a40; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-meteors { display: inline; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-dots { fill: #e9b44c; opacity: .10; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-watermark .gh-sunflower path { stroke: #e9b44c; opacity: .09; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-watermark .gh-sunflower path.gh-back { opacity: .06; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-vig0 { stop-color: #070403; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-frame { stroke: #d9a84a; opacity: .50; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-frame.gh-in { opacity: .30; }
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-stage-golden .gh-cdaisy-p { fill: #f6dfc7; }

/* Golden Hour Smooth Animations (unlocked for Electron Chromium) */
#hakimi-stage-golden .gh-halo-spin { animation: gh-spin 180s linear infinite; }
#hakimi-stage-golden .gh-flower-spin { animation: gh-spinback 240s linear infinite; }
#hakimi-stage-golden .gh-clouds-a { animation: gh-drift 46s ease-in-out infinite; }
#hakimi-stage-golden .gh-clouds-b { animation: gh-drift2 38s ease-in-out infinite; }
#hakimi-stage-golden .gh-sundisc { animation: gh-breathe 8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-fall { animation: gh-fall 20s linear infinite; }
#hakimi-stage-golden .gh-petal { animation: gh-flutter 3.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-spark { animation: gh-shimmer 4.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-glow { animation: gh-flame 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-flick { animation: gh-flick 1.7s linear infinite; transform-box: fill-box; transform-origin: 50% 70%; }
#hakimi-stage-golden .gh-meteor { opacity: 0; animation: gh-meteor 9s linear infinite; }
#hakimi-stage-golden .gh-meteor.gh-m2 { animation-duration: 14s; animation-delay: -6s; }
#hakimi-stage-golden .gh-breath { animation: gh-breath2 5.5s ease-in-out infinite; transform-origin: 1402px 1000px; }
#hakimi-stage-golden .gh-bodysway { animation: gh-bodysway 12s ease-in-out infinite; transform-origin: 1402px 1000px; }
#hakimi-stage-golden .gh-fglint { fill: #fff3d6; animation: gh-glint 6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-mote { fill: #ffd39a; animation: gh-rise 9s ease-in-out infinite; }
#hakimi-stage-golden .gh-hang { animation: gh-swing 7s ease-in-out infinite; transform-origin: 1436px 36px; }
#hakimi-stage-golden .gh-hang2 { animation: gh-swing 8.5s ease-in-out infinite; animation-delay: -3s; transform-origin: 374px 34px; }
#hakimi-stage-golden .gh-day-halo-spin { animation: gh-spin 180s linear infinite; transform-origin: 380px 380px; }
#hakimi-stage-golden .gh-breath-day { animation: gh-breath2 5.5s ease-in-out infinite; transform-origin: 380px 956px; }
#hakimi-stage-golden .gh-bodysway-day { animation: gh-bodysway 12s ease-in-out infinite; transform-origin: 380px 956px; }
#hakimi-stage-golden .gh-hang-day { animation: gh-swing 8s ease-in-out -2.5s infinite; transform-origin: 145px 4px; }
#hakimi-stage-golden .gh-tea-aura { animation: gh-tea-aura-breathe 7.5s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
#hakimi-stage-golden .gh-tea-steam { animation: gh-tea-steam-rise 5.2s ease-in-out infinite; transform-box: fill-box; transform-origin: center bottom; }
#hakimi-stage-golden .gh-tea-steam-a { animation-name: gh-tea-steam-rise-l; }
#hakimi-stage-golden .gh-tea-steam-c { animation-name: gh-tea-steam-rise-r; }
#hakimi-stage-golden .gh-tea-daisy { animation: gh-tea-daisy-fall 11s linear infinite; }
#hakimi-stage-golden .gh-tea-daisy-sway { animation: gh-tea-daisy-sway 4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }

/* Xiaoke Lookback Staggered Hair & Tassel Breeze (pure CSS rotate ±1.7°~3.4°, zero blur/shadow filters) */
#hakimi-stage-golden .gh-backhair-l { transform-origin: 154px 222px; animation: gh-hair-back-l 5.2s ease-in-out infinite; }
#hakimi-stage-golden .gh-backhair-r { transform-origin: 336px 226px; animation: gh-hair-back-r 5.8s ease-in-out -2.1s infinite; }
#hakimi-stage-golden .gh-hair-wisp-l2 { transform-origin: 66px 430px; animation: gh-hair-wisp-l2 4.4s ease-in-out -2.6s infinite; }
#hakimi-stage-golden .gh-hair-wisp-r1 { transform-origin: 340px 202px; animation: gh-hair-wisp-r1 4.1s ease-in-out -1.5s infinite; }
#hakimi-stage-golden .gh-ear-tassel { transform-origin: 304px 150px; animation: gh-tassel-ear 3.4s ease-in-out -0.6s infinite; }
#hakimi-stage-golden .gh-waist-tassel-l { transform-origin: 264px 578px; animation: gh-tassel-wl 3.8s ease-in-out -1.4s infinite; }
#hakimi-stage-golden .gh-waist-tassel-r { transform-origin: 274px 578px; animation: gh-tassel-wr 4.1s ease-in-out -2.5s infinite; }

@keyframes gh-hair-back-l { 0%, 100% { transform: rotate(-1.8deg); } 50% { transform: rotate(2.2deg); } }
@keyframes gh-hair-back-r { 0%, 100% { transform: rotate(1.7deg); } 50% { transform: rotate(-2.3deg); } }
@keyframes gh-hair-wisp-l2 { 0%, 100% { transform: rotate(-2.0deg); } 50% { transform: rotate(2.8deg); } }
@keyframes gh-hair-wisp-r1 { 0%, 100% { transform: rotate(2.1deg); } 50% { transform: rotate(-3.0deg); } }
@keyframes gh-tassel-ear { 0%, 100% { transform: rotate(-2.8deg); } 50% { transform: rotate(3.4deg); } }
@keyframes gh-tassel-wl { 0%, 100% { transform: rotate(-2.4deg); } 50% { transform: rotate(3.2deg); } }
@keyframes gh-tassel-wr { 0%, 100% { transform: rotate(-2.6deg); } 50% { transform: rotate(3.0deg); } }

@keyframes gh-tea-aura-breathe {
  0%, 100% { opacity: 0.72; transform: scale(0.97); }
  50% { opacity: 1; transform: scale(1.04); }
}
@keyframes gh-tea-steam-rise {
  0% { transform: translate(0px, 10px) scale(0.92, 0.86); opacity: 0; }
  22% { transform: translate(-4px, -10px) scale(0.98, 0.96); opacity: 0.92; }
  58% { transform: translate(5px, -34px) scale(1.05, 1.04); opacity: 0.56; }
  100% { transform: translate(-3px, -62px) scale(1.12, 1.10); opacity: 0; }
}
@keyframes gh-tea-steam-rise-l {
  0% { transform: translate(0px, 10px) scale(0.92, 0.88); opacity: 0; }
  24% { transform: translate(4px, -12px) scale(0.98, 0.96); opacity: 0.88; }
  62% { transform: translate(-5px, -36px) scale(1.06, 1.05); opacity: 0.50; }
  100% { transform: translate(3px, -60px) scale(1.12, 1.10); opacity: 0; }
}
@keyframes gh-tea-steam-rise-r {
  0% { transform: translate(0px, 10px) scale(0.92, 0.86); opacity: 0; }
  20% { transform: translate(-3px, -10px) scale(0.98, 0.96); opacity: 0.85; }
  56% { transform: translate(4px, -32px) scale(1.05, 1.04); opacity: 0.48; }
  100% { transform: translate(-4px, -58px) scale(1.10, 1.08); opacity: 0; }
}
@keyframes gh-tea-daisy-fall {
  0% { transform: translate(0px, -12px); opacity: 0; }
  12% { opacity: 1; }
  82% { opacity: 0.82; }
  100% { transform: translate(-18px, 245px); opacity: 0; }
}
@keyframes gh-tea-daisy-sway {
  0%, 100% { transform: translateX(-10px) rotate(-24deg); }
  50% { transform: translateX(10px) rotate(32deg); }
}

@keyframes gh-spin { to { transform: rotate(360deg); } }
@keyframes gh-spinback { to { transform: rotate(-360deg); } }
@keyframes gh-breathe { 0%,100% { opacity: .45; transform: scale(.97); } 50% { opacity: .70; transform: scale(1.03); } }
@keyframes gh-drift { 0%,100% { transform: translateX(0); } 50% { transform: translateX(-36px); } }
@keyframes gh-drift2 { 0%,100% { transform: translateX(0); } 50% { transform: translateX(28px); } }
@keyframes gh-swing { 0%,100% { transform: rotate(-2.5deg); } 50% { transform: rotate(2.5deg); } }
@keyframes gh-fall { 0% { transform: translate(0,-30px); opacity: 0; } 8% { opacity: .9; } 85% { opacity: .8; } 100% { transform: translate(-260px,1040px); opacity: 0; } }
@keyframes gh-flutter { 0%,100% { transform: translateX(-18px) rotate(-30deg); } 50% { transform: translateX(18px) rotate(40deg); } }
@keyframes gh-glint { 0%,100% { opacity: 0; transform: scale(.3) rotate(0deg); } 50% { opacity: .95; transform: scale(1) rotate(45deg); } }
@keyframes gh-twinkle { 0%,100% { opacity: .12; } 50% { opacity: .90; } }
@keyframes gh-shimmer { 0%,100% { opacity: .60; transform: scale(.85); } 50% { opacity: 1; transform: scale(1.05); } }
@keyframes gh-flame { 0%,100% { opacity: .55; transform: scale(.92); } 40% { opacity: 1; transform: scale(1.06); } 70% { opacity: .75; transform: scale(.97); } }
@keyframes gh-flick {
  0% { opacity: .72; transform: scale(1); }
  13% { opacity: .86; transform: scale(1.08, 1.04); }
  21% { opacity: .68; transform: scale(.95); }
  38% { opacity: .80; transform: scale(1.03); }
  52% { opacity: .64; transform: scale(.93, .97); }
  61% { opacity: .84; transform: scale(1.06); }
  80% { opacity: .70; transform: scale(.98); }
  100% { opacity: .72; transform: scale(1); }
}
@keyframes gh-meteor { 0% { transform: translateX(0); opacity: 0; } 2% { opacity: 1; } 11% { transform: translateX(-560px); opacity: 0; } 100% { transform: translateX(-560px); opacity: 0; } }
@keyframes gh-breath2 { 0%,100% { transform: scale(1, 1); } 45% { transform: scale(1.005, 1.013); } }
@keyframes gh-bodysway { 0%,100% { transform: rotate(-.45deg); } 50% { transform: rotate(.55deg); } }
@keyframes gh-rise { 0% { transform: translateY(0); opacity: 0; } 20% { opacity: .85; } 80% { opacity: .5; } 100% { transform: translateY(-170px); opacity: 0; } }

@media (prefers-reduced-motion: reduce) {
  #hakimi-stage-golden .gh-halo-spin,
  #hakimi-stage-golden .gh-flower-spin,
  #hakimi-stage-golden .gh-clouds-a,
  #hakimi-stage-golden .gh-clouds-b,
  #hakimi-stage-golden .gh-sundisc,
  #hakimi-stage-golden .gh-fall,
  #hakimi-stage-golden .gh-petal,
  #hakimi-stage-golden .gh-spark,
  #hakimi-stage-golden .gh-star,
  #hakimi-stage-golden .gh-astar,
  #hakimi-stage-golden .gh-glow,
  #hakimi-stage-golden .gh-flick,
  #hakimi-stage-golden .gh-breath,
  #hakimi-stage-golden .gh-bodysway,
  #hakimi-stage-golden .gh-fglint,
  #hakimi-stage-golden .gh-mote,
  #hakimi-stage-golden .gh-hang,
  #hakimi-stage-golden .gh-hang2,
  #hakimi-stage-golden .gh-day-halo-spin,
  #hakimi-stage-golden .gh-breath-day,
  #hakimi-stage-golden .gh-bodysway-day,
  #hakimi-stage-golden .gh-hang-day,
  #hakimi-stage-golden .gh-sun-pendant-spin,
  #hakimi-stage-golden .gh-tea-aura,
  #hakimi-stage-golden .gh-tea-steam,
  #hakimi-stage-golden .gh-tea-daisy,
  #hakimi-stage-golden .gh-tea-daisy-sway,
  #hakimi-stage-golden .gh-backhair-l,
  #hakimi-stage-golden .gh-backhair-r,
  #hakimi-stage-golden .gh-hair-wisp-l2,
  #hakimi-stage-golden .gh-hair-wisp-r1,
  #hakimi-stage-golden .gh-ear-tassel,
  #hakimi-stage-golden .gh-waist-tassel-l,
  #hakimi-stage-golden .gh-waist-tassel-r {
    animation: none !important;
  }
  #hakimi-stage-golden .gh-meteors,
  #hakimi-stage-golden .gh-fall,
  #hakimi-stage-golden .gh-mote,
  #hakimi-stage-golden .gh-tea-steam-group,
  #hakimi-stage-golden .gh-tea-daisies { display: none !important; }
}

/* ==========================================================================
   Golden Hour UI Surfaces — Warm Night (🌙 暖夜)
   ========================================================================== */
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="chrome"] {
  background: rgba(28, 21, 17, 0.94) !important;
  background-color: rgba(28, 21, 17, 0.94) !important;
  border-color: rgba(217, 168, 74, 0.16) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="chrome-btn"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="chrome-btn"]:hover {
  background: rgba(229, 115, 58, 0.22) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="sidebar"] {
  background: linear-gradient(180deg, #1c1511 0%, #231b16 100%) !important;
  background-color: #1c1511 !important;
  border-right: 1px solid rgba(217, 168, 74, 0.18) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="sidebar-row"] {
  background: rgba(40, 32, 27, 0.54) !important;
  background-color: rgba(40, 32, 27, 0.54) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="sidebar-active"] {
  background: linear-gradient(90deg, rgba(229, 115, 58, 0.30), rgba(217, 168, 74, 0.16)) !important;
  background-color: rgba(229, 115, 58, 0.24) !important;
  border: 1px solid rgba(217, 168, 74, 0.52) !important;
  box-shadow: inset 3px 0 0 rgba(229, 115, 58, 0.92), 0 4px 14px rgba(10, 6, 4, 0.34) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark {
  --background: #1d1613 !important;
  --body-background: #1d1613 !important;
  --content: #1e1713 !important;
  --shell: #1a1310 !important;
  --shell-canvas: #1a1310 !important;
  --sidebar: #1c1511 !important;
  --sidebar-secondary: #261d18 !important;
  --sidebar-muted: #1c1511 !important;
  --panel: #1c1511 !important;
  --panel-background: #1c1511 !important;
  --surface: #1c1511 !important;
  --popover: #241b16 !important;
  --card: #241b16 !important;
  --muted: #261d18 !important;
  --secondary: #2d221c !important;
  --onyx-frame: #1c1511 !important;
  --onyx-well: #19130f !important;
  --onyx-raised: #241b16 !important;
  --color-background: #1d1613 !important;
  --color-sidebar: #1c1511 !important;
  --color-popover: #241b16 !important;
  --color-card: #241b16 !important;
  --color-muted: #261d18 !important;
  --color-secondary: #2d221c !important;
  --editor-line-number-foreground: #8c7664 !important;
  --editor-code-block-background: #241b16 !important;
  --vscode-editor-background: #1e1713 !important;
  --vscode-editorGutter-background: #19130f !important;
  --vscode-breadcrumb-background: #1c1511 !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="pane"] {
  background: rgba(28, 21, 17, 0.98) !important;
  background-color: #1c1511 !important;
  border-color: rgba(217, 168, 74, 0.18) !important;
  border-left: 1px solid rgba(217, 168, 74, 0.18) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor,
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor-background,
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor .inputarea.ime-input,
html.hakimi-skin-golden.hakimi-golden-dark :has(> .monaco-editor) {
  background: #1e1713 !important;
  background-color: #1e1713 !important;
}
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor .margin {
  background: #19130f !important;
  background-color: #19130f !important;
}
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor .view-overlays .current-line {
  background-color: rgba(217, 168, 74, 0.09) !important;
  border-color: rgba(217, 168, 74, 0.16) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor .line-numbers {
  color: #8c7664 !important;
}
html.hakimi-skin-golden.hakimi-golden-dark .monaco-editor .line-numbers.active-line-number {
  color: #e9b44c !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="composer"] {
  background: linear-gradient(155deg, rgba(40, 32, 27, 0.88), rgba(28, 21, 17, 0.92)) !important;
  background-color: rgba(35, 27, 22, 0.90) !important;
  backdrop-filter: blur(12px) saturate(1.12);
  border: 1.5px solid rgba(217, 168, 74, 0.50) !important;
  outline: none !important;
  box-shadow:
    0 0 0 1px rgba(229, 115, 58, 0.18),
    0 10px 30px rgba(12, 7, 4, 0.54),
    inset 0 1px 0 rgba(244, 235, 225, 0.12) !important;
  transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="composer"]:focus-within {
  border-color: rgba(229, 115, 58, 0.84) !important;
  box-shadow:
    0 0 0 1px rgba(217, 168, 74, 0.34),
    0 0 24px rgba(229, 115, 58, 0.24),
    0 10px 32px rgba(12, 7, 4, 0.60) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="composer"] > div {
  border-color: rgba(217, 168, 74, 0.18) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="card"] {
  background: rgba(35, 27, 22, 0.90) !important;
  background-color: rgba(35, 27, 22, 0.90) !important;
  border: 1px solid rgba(217, 168, 74, 0.28) !important;
  backdrop-filter: blur(12px) saturate(1.1);
  box-shadow: 0 8px 26px rgba(10, 6, 4, 0.50) !important;
}
html.hakimi-skin-golden.hakimi-golden-dark [data-hk-surface="bubble"] {
  background: rgba(62, 38, 28, 0.84) !important;
  background-color: rgba(62, 38, 28, 0.84) !important;
  border: 1px solid rgba(229, 115, 58, 0.42) !important;
  backdrop-filter: blur(8px);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-file-ctxmenu {
  background: rgba(28, 21, 17, 0.96);
  border-color: rgba(217, 168, 74, 0.46);
  box-shadow: 0 12px 34px rgba(10, 6, 4, 0.68), 0 0 0 1px rgba(229, 115, 58, 0.16);
  color: #f4ebe1;
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-file-ctxmenu .hk-ctx-header {
  border-bottom-color: rgba(217, 168, 74, 0.18);
  color: rgba(217, 168, 74, 0.92);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-file-ctxmenu .hk-ctx-item {
  color: rgba(244, 235, 225, 0.94);
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-file-ctxmenu .hk-ctx-item:hover {
  background: rgba(229, 115, 58, 0.26);
  color: #fff8ee;
}
html.hakimi-skin-golden.hakimi-golden-dark #hakimi-file-toast {
  background: rgba(35, 27, 22, 0.95);
  border-color: rgba(217, 168, 74, 0.50);
  color: #f4ebe1;
}

/* ==========================================================================
   Golden Hour UI Surfaces — Warm Daylight Paper (🌤 白昼 · 全量原生浅色变量体系)
   ========================================================================== */
html.hakimi-skin-golden.hakimi-golden-light {
  color-scheme: light !important;

  /* 1. 统一白昼语义色板（单一真相来源，禁止下游写死颜色） */
  --gh-day-bg: #f7efe3;
  --gh-day-bg-deep: #f0e6d6;
  --gh-day-surface: #f5eee4;
  --gh-day-surface-glass: rgba(245, 238, 228, 0.94);
  --gh-day-card: #faf6ef;
  --gh-day-card-glass: rgba(250, 246, 239, 0.95);
  --gh-day-hover: #efe3d2;
  --gh-day-active: #e8d7c0;
  --gh-day-bubble: rgba(238, 222, 200, 0.90);
  --gh-day-ink: #2b2118;
  --gh-day-ink-2: #4e3f32;
  --gh-day-ink-muted: #705d4d;
  --gh-day-accent: #d4622b;
  --gh-day-accent-hover: #be521e;
  --gh-day-accent-fg: #fffaf3;
  --gh-day-accent-soft: rgba(212, 98, 43, 0.14);
  --gh-day-accent-soft-2: rgba(212, 98, 43, 0.22);
  --gh-day-gold: #c99238;
  --gh-day-border: #d9c5aa;
  --gh-day-border-strong: #c8ae8c;
  --gh-day-border-subtle: rgba(154, 118, 76, 0.24);
  --gh-day-focus-ring: rgba(212, 98, 43, 0.34);
  --gh-day-highlight: rgba(255, 252, 246, 0.78);
  --gh-day-shadow: rgba(92, 62, 34, 0.14);
  --gh-day-shadow-strong: rgba(92, 62, 34, 0.22);
  --gh-day-scroll-track: rgba(217, 197, 170, 0.22);
  --gh-day-scroll-thumb: rgba(154, 118, 76, 0.36);
  --gh-day-scroll-thumb-hover: rgba(212, 98, 43, 0.62);
  --gh-day-code-inline-bg: rgba(201, 146, 56, 0.18);
  --gh-day-code-inline-fg: #8c3d18;
  --gh-day-code-bg: #f3eadc;
  --gh-day-code-fg: #2b2118;
  --gh-day-diff-ins-line: rgba(61, 122, 58, 0.12);
  --gh-day-diff-ins-text: rgba(61, 122, 58, 0.24);
  --gh-day-diff-del-line: rgba(184, 51, 51, 0.11);
  --gh-day-diff-del-text: rgba(184, 51, 51, 0.22);
  --gh-day-syntax-fg: #2b2118;
  --gh-day-syntax-comment: #8a7868;
  --gh-day-syntax-punctuation: #6e5a49;
  --gh-day-syntax-property: #a63a50;
  --gh-day-syntax-deleted: #b83333;
  --gh-day-syntax-inserted: #3d7a3a;
  --gh-day-syntax-tag: #a63a50;
  --gh-day-syntax-constant: #9c4a1a;
  --gh-day-syntax-number: #8b4789;
  --gh-day-syntax-string: #3b7236;
  --gh-day-syntax-attr-name: #3b7236;
  --gh-day-syntax-builtin: #3b7236;
  --gh-day-syntax-operator: #8f5c28;
  --gh-day-syntax-variable: #b85d19;
  --gh-day-syntax-attr-value: #1f6c8a;
  --gh-day-syntax-keyword: #1f6c8a;
  --gh-day-syntax-function: #b8425e;
  --gh-day-syntax-class-name: #a85520;
  --gh-day-syntax-regex: #b85d19;

  /* 2. 映射到 Antigravity 全部原生语义 CSS 变量（覆盖内联深色令牌，切回夜晚自动还原） */
  --background: var(--gh-day-bg) !important;
  --body-background: var(--gh-day-bg) !important;
  --content: var(--gh-day-bg) !important;
  --shell: var(--gh-day-bg-deep) !important;
  --shell-canvas: var(--gh-day-bg-deep) !important;
  --sidebar: var(--gh-day-bg-deep) !important;
  --sidebar-secondary: var(--gh-day-hover) !important;
  --sidebar-muted: var(--gh-day-bg-deep) !important;
  --panel: var(--gh-day-surface) !important;
  --panel-background: var(--gh-day-surface) !important;
  --surface: var(--gh-day-surface) !important;
  --popover: var(--gh-day-card) !important;
  --card: var(--gh-day-card) !important;
  --color-popover: var(--gh-day-card) !important;
  --card-border: var(--gh-day-border-strong) !important;
  --glass: var(--gh-day-card-glass) !important;
  --glass-border: var(--gh-day-border) !important;
  --glass-highlight: var(--gh-day-highlight) !important;
  --secondary: var(--gh-day-hover) !important;
  --muted: var(--gh-day-surface) !important;
  --border: var(--gh-day-border) !important;
  --foreground: var(--gh-day-ink) !important;
  --secondary-foreground: var(--gh-day-ink-2) !important;
  --muted-foreground: var(--gh-day-ink-muted) !important;
  --placeholder: var(--gh-day-ink-muted) !important;
  --primary: var(--gh-day-accent) !important;
  --primary-foreground: var(--gh-day-accent-fg) !important;
  --cta: var(--gh-day-accent) !important;
  --cta-foreground: var(--gh-day-accent-fg) !important;
  --accent: var(--gh-day-accent-soft) !important;
  --accent-foreground: var(--gh-day-ink) !important;
  --link: var(--gh-day-accent) !important;
  --code-foreground: var(--gh-day-code-inline-fg) !important;
  --onyx-frame: var(--gh-day-surface) !important;
  --onyx-well: var(--gh-day-bg-deep) !important;
  --onyx-raised: var(--gh-day-card) !important;
  --onyx-selected: var(--gh-day-active) !important;
  --onyx-key: var(--gh-day-hover) !important;
  --scrim: var(--gh-day-shadow-strong) !important;
  --home-glow: var(--gh-day-accent-soft) !important;
  --editor-line-number-foreground: var(--gh-day-ink-muted) !important;
  --editor-code-block-background: var(--gh-day-code-bg) !important;
  --editor-selection-background: var(--gh-day-accent-soft-2) !important;
  --vscode-editor-background: var(--gh-day-card) !important;
  --vscode-editorGutter-background: var(--gh-day-surface) !important;
  --vscode-breadcrumb-background: var(--gh-day-surface) !important;
  --editor-diff-inserted-line-background: var(--gh-day-diff-ins-line) !important;
  --editor-diff-inserted-text-background: var(--gh-day-diff-ins-text) !important;
  --editor-diff-removed-line-background: var(--gh-day-diff-del-line) !important;
  --editor-diff-removed-text-background: var(--gh-day-diff-del-text) !important;
  --scrollbar-shadow: var(--gh-day-shadow) !important;
  --color-background: var(--gh-day-bg) !important;
  --color-foreground: var(--gh-day-ink) !important;
  --color-card: var(--gh-day-card) !important;
  --color-sidebar: var(--gh-day-bg-deep) !important;
  --color-muted: var(--gh-day-surface) !important;
  --color-secondary: var(--gh-day-hover) !important;
  --destructive-foreground: #fffaf3 !important;
  --color-border: var(--gh-day-border) !important;
  --color-primary: var(--gh-day-accent) !important;
  --color-primary-foreground: var(--gh-day-accent-fg) !important;
  --color-cta: var(--gh-day-accent) !important;
  --color-cta-foreground: var(--gh-day-accent-fg) !important;
  --color-secondary-foreground: var(--gh-day-ink-2) !important;
  --color-muted-foreground: var(--gh-day-ink-muted) !important;
  --color-accent: var(--gh-day-accent-soft) !important;
  --color-accent-foreground: var(--gh-day-ink) !important;
  --color-destructive-foreground: #fffaf3 !important;
}

/* 同步覆盖 Antigravity 内联写在 document.body.style 上的 Prism 深色语法令牌 */
html.hakimi-skin-golden.hakimi-golden-light,
html.hakimi-skin-golden.hakimi-golden-light body {
  --syntax-default-fg: var(--gh-day-syntax-fg) !important;
  --syntax-comment: var(--gh-day-syntax-comment) !important;
  --syntax-punctuation: var(--gh-day-syntax-punctuation) !important;
  --syntax-property: var(--gh-day-syntax-property) !important;
  --syntax-deleted: var(--gh-day-syntax-deleted) !important;
  --syntax-inserted: var(--gh-day-syntax-inserted) !important;
  --syntax-tag: var(--gh-day-syntax-tag) !important;
  --syntax-constant: var(--gh-day-syntax-constant) !important;
  --syntax-number: var(--gh-day-syntax-number) !important;
  --syntax-string: var(--gh-day-syntax-string) !important;
  --syntax-attr-name: var(--gh-day-syntax-attr-name) !important;
  --syntax-builtin: var(--gh-day-syntax-builtin) !important;
  --syntax-operator: var(--gh-day-syntax-operator) !important;
  --syntax-variable: var(--gh-day-syntax-variable) !important;
  --syntax-attr-value: var(--gh-day-syntax-attr-value) !important;
  --syntax-keyword: var(--gh-day-syntax-keyword) !important;
  --syntax-function: var(--gh-day-syntax-function) !important;
  --syntax-class-name: var(--gh-day-syntax-class-name) !important;
  --syntax-regex: var(--gh-day-syntax-regex) !important;
}

html.hakimi-skin-golden.hakimi-golden-light body {
  color-scheme: light !important;
  color: var(--gh-day-ink) !important;
}

/* 3. 白昼表面与容器（全部引用 --gh-day-* 变量） */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="chrome"] {
  background: var(--gh-day-bg) !important;
  background-color: var(--gh-day-bg) !important;
  border-color: var(--gh-day-border) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="chrome"] [data-hk-surface="chrome"] {
  background: transparent !important;
  background-color: transparent !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="chrome-btn"] {
  background: transparent !important;
  background-color: transparent !important;
  color: var(--gh-day-ink-2) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="chrome-btn"]:hover {
  background: var(--gh-day-accent-soft) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="sidebar"] {
  background: linear-gradient(180deg, var(--gh-day-bg-deep) 0%, var(--gh-day-surface) 100%) !important;
  background-color: var(--gh-day-bg-deep) !important;
  border-right: 1px solid var(--gh-day-border) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="sidebar-row"] {
  background: var(--gh-day-hover) !important;
  background-color: var(--gh-day-hover) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="sidebar-active"] {
  background: linear-gradient(90deg, var(--gh-day-accent-soft-2), var(--gh-day-accent-soft)) !important;
  background-color: var(--gh-day-accent-soft) !important;
  border: 1px solid var(--gh-day-border-strong) !important;
  box-shadow: inset 3px 0 0 var(--gh-day-accent), 0 3px 10px var(--gh-day-shadow) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="pane"] {
  background: var(--gh-day-bg) !important;
  background-color: var(--gh-day-bg) !important;
  border-color: var(--gh-day-border) !important;
  border-left: 1px solid var(--gh-day-border) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor,
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor-background,
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor .inputarea.ime-input,
html.hakimi-skin-golden.hakimi-golden-light :has(> .monaco-editor) {
  background: var(--gh-day-card) !important;
  background-color: var(--gh-day-card) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor .margin {
  background: var(--gh-day-surface) !important;
  background-color: var(--gh-day-surface) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor .view-overlays .current-line {
  background-color: var(--gh-day-accent-soft) !important;
  border-color: var(--gh-day-border-subtle) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor .line-numbers {
  color: var(--gh-day-ink-muted) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .monaco-editor .line-numbers.active-line-number {
  color: var(--gh-day-accent) !important;
}

/* 输入框整体（含原生 .surface-composer / .surface-composer-card 与外圈柔光） */
html.hakimi-skin-golden.hakimi-golden-light .surface-composer,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] {
  background: linear-gradient(155deg, var(--gh-day-card-glass), var(--gh-day-surface-glass)) !important;
  background-color: var(--gh-day-card-glass) !important;
  backdrop-filter: blur(10px);
  border: 1.5px solid var(--gh-day-border-strong) !important;
  outline: none !important;
  color: var(--gh-day-ink) !important;
  box-shadow:
    0 0 0 1px var(--gh-day-border-subtle),
    0 8px 24px var(--gh-day-shadow),
    inset 0 1px 0 var(--gh-day-highlight) !important;
  transition: border-color 0.22s ease, box-shadow 0.22s ease;
}
html.hakimi-skin-golden.hakimi-golden-light .surface-composer:focus-within,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"]:focus-within {
  border-color: var(--gh-day-accent) !important;
  box-shadow:
    0 0 0 2px var(--gh-day-focus-ring),
    0 8px 26px var(--gh-day-shadow-strong) !important;
}
html.hakimi-skin-golden.hakimi-golden-light .surface-composer-card {
  background: transparent !important;
  border-color: var(--gh-day-border-subtle) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] :is(div, form) {
  border-color: var(--gh-day-border-subtle);
}

/* 卡片、弹出菜单、下拉栏、对话气泡 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="card"],
html.hakimi-skin-golden.hakimi-golden-light [role="menu"],
html.hakimi-skin-golden.hakimi-golden-light [role="listbox"],
html.hakimi-skin-golden.hakimi-golden-light [data-radix-popper-content-wrapper] > div {
  background: var(--gh-day-card-glass) !important;
  background-color: var(--gh-day-card-glass) !important;
  border: 1px solid var(--gh-day-border) !important;
  color: var(--gh-day-ink) !important;
  backdrop-filter: blur(12px);
  box-shadow: 0 10px 28px var(--gh-day-shadow-strong) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [role="menuitem"]:hover,
html.hakimi-skin-golden.hakimi-golden-light [role="menuitem"][data-highlighted],
html.hakimi-skin-golden.hakimi-golden-light [role="option"]:hover,
html.hakimi-skin-golden.hakimi-golden-light [role="option"][data-highlighted],
html.hakimi-skin-golden.hakimi-golden-light [role="option"][aria-selected="true"] {
  background: var(--gh-day-hover) !important;
  color: var(--gh-day-ink) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="bubble"] {
  background: var(--gh-day-bubble) !important;
  background-color: var(--gh-day-bubble) !important;
  border: 1px solid var(--gh-day-border-strong) !important;
  color: var(--gh-day-ink) !important;
  backdrop-filter: blur(6px);
}

/* 4. 输入框、工具栏（路径/分支/模型选择/Default）、下拉栏、图标、发送按钮、悬停与聚焦 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] {
  color: var(--gh-day-ink);
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] a:not([role="button"]):not([class*="bg-"]):not([class*="btn" i]):not([class*="button" i]):not([class*="badge" i]):not([class*="pill" i]) {
  color: var(--gh-day-accent);
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-primary"],
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-cta"],
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-destructive"],
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="text-primary-foreground"],
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="text-cta-foreground"],
html.hakimi-skin-golden.hakimi-golden-light [data-hk-cta-fg="light"] {
  color: var(--gh-day-accent-fg) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-primary"] *,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-cta"] *,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(a, button)[class*="bg-destructive"] *,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-cta-fg="light"] * {
  color: var(--gh-day-accent-fg) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(textarea, input) {
  color: var(--gh-day-ink) !important;
  caret-color: var(--gh-day-accent) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(textarea, input)::placeholder {
  color: var(--gh-day-ink-muted) !important;
}
/* 交互控件（下拉按钮、工具栏按钮、图标）统一浅色悬停与聚焦 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(button, [role="combobox"], [role="tab"]):focus-visible,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(input, textarea, select):focus-visible {
  outline: 2px solid var(--gh-day-focus-ring) !important;
  outline-offset: 1px;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button:not([disabled]):hover,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] [role="combobox"]:hover {
  background-color: var(--gh-day-hover);
  color: var(--gh-day-ink);
}
/* 发送按钮 / 主强调按钮：焦橙背景 + 亮奶油文字与图标 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[type="submit"]:not([disabled]),
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="Send" i]:not([disabled]),
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="发送"]:not([disabled]) {
  background-color: var(--gh-day-accent) !important;
  color: var(--gh-day-accent-fg) !important;
  border-color: var(--gh-day-accent) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[type="submit"]:not([disabled]):hover,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="Send" i]:not([disabled]):hover,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="发送"]:not([disabled]):hover {
  background-color: var(--gh-day-accent-hover) !important;
  color: var(--gh-day-accent-fg) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[type="submit"] svg,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="Send" i] svg,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-surface="composer"] button[aria-label*="发送"] svg {
  color: var(--gh-day-accent-fg) !important;
}

/* 行内代码与代码块（统一暖羊皮纸浅色体系，避免外层 <pre> 包装器漏出深底） */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :not(pre) > code {
  background: var(--gh-day-code-inline-bg) !important;
  color: var(--gh-day-code-inline-fg) !important;
  border: 1px solid var(--gh-day-border);
}
/* Markdown / Tool arguments 的外层 <pre> 包裹内层代码卡片时保持透明无边框 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] pre:has(> div) {
  background: transparent !important;
  background-color: transparent !important;
  border: none !important;
  box-shadow: none !important;
  color: var(--gh-day-code-fg) !important;
}
/* 直接承载代码的纯 <pre> 与顶层 Prism pre[class*="language-"] 使用暖奶油纸面 */
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] pre:not(:has(> div)):not(pre pre),
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] pre[class*="language-"]:not(:has(> div)):not(pre pre) {
  background: var(--gh-day-code-bg) !important;
  background-color: var(--gh-day-code-bg) !important;
  border: 1px solid var(--gh-day-border) !important;
  color: var(--gh-day-code-fg) !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] pre > code,
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] pre code[class*="language-"] {
  background: transparent !important;
  border: none !important;
  text-shadow: none !important;
}
html.hakimi-skin-golden.hakimi-golden-light [data-hk-app-root="1"] :is(code, pre)[class*="language-"] {
  text-shadow: none !important;
}

/* 5. 浅色暖棕滚动条 */
html.hakimi-skin-golden.hakimi-golden-light,
html.hakimi-skin-golden.hakimi-golden-light * {
  scrollbar-color: var(--gh-day-scroll-thumb) var(--gh-day-scroll-track);
}
html.hakimi-skin-golden.hakimi-golden-light ::-webkit-scrollbar-track {
  background: var(--gh-day-scroll-track) !important;
}
html.hakimi-skin-golden.hakimi-golden-light ::-webkit-scrollbar-thumb {
  background-color: var(--gh-day-scroll-thumb) !important;
  border-radius: 999px;
}
html.hakimi-skin-golden.hakimi-golden-light ::-webkit-scrollbar-thumb:hover {
  background-color: var(--gh-day-scroll-thumb-hover) !important;
}

/* 6. 右键菜单与 Toast（全部使用 --gh-day-* 变量） */
html.hakimi-skin-golden.hakimi-golden-light #hakimi-file-ctxmenu {
  background: var(--gh-day-card-glass);
  border-color: var(--gh-day-border-strong);
  box-shadow: 0 12px 30px var(--gh-day-shadow-strong), 0 0 0 1px var(--gh-day-accent-soft);
  color: var(--gh-day-ink);
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-file-ctxmenu .hk-ctx-header {
  border-bottom-color: var(--gh-day-border);
  color: var(--gh-day-accent);
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-file-ctxmenu .hk-ctx-item {
  color: var(--gh-day-ink);
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-file-ctxmenu .hk-ctx-item:hover {
  background: var(--gh-day-hover);
  color: var(--gh-day-ink);
}
html.hakimi-skin-golden.hakimi-golden-light #hakimi-file-toast {
  background: var(--gh-day-card-glass);
  border-color: var(--gh-day-border-strong);
  box-shadow: 0 8px 22px var(--gh-day-shadow-strong);
  color: var(--gh-day-ink);
}
"""
