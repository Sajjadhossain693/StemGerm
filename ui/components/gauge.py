"""Animated score visuals: semicircular risk gauge, score ring and z-score / pathway bars.

Pure SVG/HTML strings (render with ``st.markdown(..., unsafe_allow_html=True)``). Motion is CSS
only (``ui/css/stitch.css`` → ``.sg-gauge``, ``.sg-ring``, ``.sg-zbar``, ``.sg-pbar``) and is
disabled under ``prefers-reduced-motion: reduce``; the final state is always the resting state,
so a static screenshot or a print shows the correct value.
"""
from __future__ import annotations

import math

from ui.components.cards import esc
from ui.tokens import STATUS, STATUS_FILL

_ARC = "M 20 110 A 90 90 0 0 1 200 110"  # left → right semicircle, centre (110, 110), r = 90


def _clamp(v: float, lo: float = 0.0, hi: float = 100.0) -> float:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return lo
    if math.isnan(v):
        return lo
    return max(lo, min(hi, v))


def risk_gauge_html(value: float, band_label: str, tone: str, thresholds: tuple[float, float] = (35, 65),
                    title: str = "Tumorigenicity risk") -> str:
    """Semicircle gauge with safe / moderate / high bands, a sweeping value arc and a needle."""
    v = _clamp(value)
    t1, t2 = thresholds
    ang = -90 + 180 * v / 100  # needle rotation, -90° = 0 %, +90° = 100 %
    fill = STATUS_FILL.get(tone, STATUS_FILL["neutral"])
    label = (f"{title} {v:.1f} percent, {band_label}. Bands: safe below {t1:.0f}, "
             f"moderate {t1:.0f} to {t2:.0f}, high {t2:.0f} and above.")
    bands = (
        f'<path d="{_ARC}" pathLength="100" class="band" stroke="#D1FAE5" stroke-dasharray="{t1} 100"/>'
        f'<path d="{_ARC}" pathLength="100" class="band" stroke="#FEF3C7" '
        f'stroke-dasharray="0 {t1} {t2 - t1} 100"/>'
        f'<path d="{_ARC}" pathLength="100" class="band" stroke="#FFE4E6" '
        f'stroke-dasharray="0 {t2} {100 - t2} 100"/>'
    )
    ticks = "".join(
        f'<line x1="110" y1="14" x2="110" y2="26" transform="rotate({-90 + 180 * t / 100:.1f} 110 110)" class="tick"/>'
        for t in thresholds
    )
    return (
        f'<div class="sg-gauge" role="img" aria-label="{esc(label)}" style="--off:{100 - v:.2f};--ang:{ang:.2f}deg">'
        f'<svg viewBox="0 0 220 128" width="100%" aria-hidden="true">'
        f"{bands}{ticks}"
        f'<path d="{_ARC}" pathLength="100" class="value" stroke="{fill}"/>'
        f'<g class="needle"><line x1="110" y1="110" x2="110" y2="34"/><circle cx="110" cy="110" r="7"/></g>'
        f"</svg>"
        f'<div class="readout"><b data-sg-countup style="color:{STATUS.get(tone, STATUS["neutral"])}">{v:.1f}%</b>'
        f"<span>{esc(band_label)}</span></div>"
        f'<div class="scale"><span>0</span><span>{t1:.0f}</span><span>{t2:.0f}</span><span>100</span></div>'
        f"</div>"
    )


def score_ring_html(value: float, title: str, caption: str = "", color: str = "#0D9488") -> str:
    """Circular 0–100 score ring with a sweeping arc and counting number."""
    v = _clamp(value)
    return (
        f'<div class="sg-ring" role="img" aria-label="{esc(title)} {v:.1f} percent" style="--off:{100 - v:.2f}">'
        f'<svg viewBox="0 0 120 120" aria-hidden="true">'
        f'<circle cx="60" cy="60" r="50" class="track"/>'
        f'<circle cx="60" cy="60" r="50" pathLength="100" class="value" stroke="{color}" '
        f'transform="rotate(-90 60 60)"/></svg>'
        f'<div class="inner"><b data-sg-countup>{v:.1f}%</b><span>{esc(title)}</span></div>'
        f"{f'<small>{esc(caption)}</small>' if caption else ''}"
        f"</div>"
    )


def zbar_html(z: float, tone: str, limit: float = 4.0) -> str:
    """Centred z-score bar (0 in the middle); width grows from the centre."""
    try:
        zf = float(z)
    except (TypeError, ValueError):
        zf = float("nan")
    if math.isnan(zf):
        return '<div class="sg-zbar is-missing" aria-hidden="true"><i></i></div>'
    w = min(abs(zf), limit) / limit * 50
    left = 50 if zf >= 0 else 50 - w
    fill = STATUS_FILL.get(tone, STATUS_FILL["neutral"])
    return (f'<div class="sg-zbar" aria-hidden="true"><i style="left:{left:.1f}%;width:{w:.1f}%;'
            f'background:{fill}"></i></div>')


def pathway_bars_html(pathways: dict[str, float]) -> str:
    """Horizontal 0–100 activity bars with the reference level (50) marked."""
    rows = []
    for i, (name, val) in enumerate(pathways.items()):
        v = _clamp(val)
        tone = "risk" if v >= 70 else "caution" if v >= 60 else "safe" if v <= 55 else "neutral"
        fill = STATUS_FILL.get(tone, STATUS_FILL["neutral"])
        rows.append(
            f'<div class="sg-pbar" style="--i:{i}"><div class="lbl"><span>{esc(name)}</span>'
            f'<b class="sgc-num">{v:.0f}</b></div>'
            f'<div class="track"><i style="width:{v:.1f}%;background:{fill}"></i><em></em></div></div>'
        )
    return ('<div class="sg-pbars" role="list" aria-label="Pathway activity, 50 is the reference level">'
            + "".join(rows) + "</div>")
