"""Stitch redesign: top bar, landing hero, lower editorial sections and the interaction script.

Everything here returns trusted HTML (text arguments are escaped) for ``st.markdown(...,
unsafe_allow_html=True)``, except :func:`render_interactions`, which mounts one small script
with ``st.html(..., unsafe_allow_javascript=True)`` for scroll reveal, count-up numbers, card
spotlight, hero tilt and smooth in-page navigation.
"""
from __future__ import annotations

import streamlit as st

from ui.components.cards import esc
from ui.icons import icon

# Cell colours per tone: (highlight, body, deep, spike, orbit)
_CELL_TONES = {
    "safe": ("#6EE7B7", "#059669", "#064E3B", "#047857", "#D1FAE5"),
    "brand": ("#5EEAD4", "#0D9488", "#134E4A", "#0F766E", "#CCFBF1"),
    "caution": ("#FCD34D", "#D97706", "#78350F", "#B45309", "#FDE68A"),
    "risk": ("#FDA4AF", "#E11D48", "#881337", "#BE123C", "#FECDD3"),
}


def cell_svg(tone: str = "brand", size: int = 200, uid: str = "a") -> str:
    """Minimal animated stem-cell glyph (floating body, orbit ring, breathing receptors)."""
    hi, mid, deep, spike, orbit = _CELL_TONES.get(tone, _CELL_TONES["brand"])
    g = f"sgCell{uid}"
    spikes = [(100, 32, 100, 18), (100, 168, 100, 182), (32, 100, 18, 100), (168, 100, 182, 100),
              (52, 52, 42, 42), (148, 148, 158, 158), (148, 52, 158, 42), (52, 148, 42, 158)]
    tips = [(100, 16, 5), (100, 184, 5), (16, 100, 5), (184, 100, 5),
            (40, 40, 4.5), (160, 160, 4.5), (160, 40, 4.5), (40, 160, 4.5)]
    lines = "".join(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}"/>' for a, b, c, d in spikes)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in tips)
    return (
        f'<div class="sg-cell"><svg viewBox="0 0 200 200" width="{size}" height="{size}" role="img" '
        f'aria-label="Animated stem cell, {esc(tone)} state">'
        f'<defs><radialGradient id="{g}" cx="38%" cy="32%" r="65%">'
        f'<stop offset="0%" stop-color="{hi}"/><stop offset="55%" stop-color="{mid}"/><stop offset="100%" stop-color="{deep}"/>'
        f"</radialGradient></defs>"
        f'<circle class="orbit" cx="100" cy="100" r="92" fill="none" stroke="{orbit}" stroke-width="1" stroke-dasharray="2 8"/>'
        f'<g class="float">'
        f'<circle class="orbit2" cx="100" cy="100" r="84" fill="none" stroke="{orbit}" stroke-width="1.5" stroke-dasharray="6 6"/>'
        f'<g class="spikes"><g stroke="{spike}" stroke-width="4" stroke-linecap="round">{lines}</g>'
        f'<g fill="{mid}">{dots}</g></g>'
        f'<circle class="body" cx="100" cy="100" r="54" fill="url(#{g})"/>'
        f'<ellipse cx="86" cy="80" rx="20" ry="12" fill="#FFFFFF" opacity=".18" transform="rotate(-24 86 80)"/>'
        f'<g><circle class="organelle" cx="82" cy="86" r="10" fill="#99F6E4" opacity=".55"/>'
        f'<circle class="organelle" cx="118" cy="112" r="7" fill="#FEF3C7" opacity=".85"/>'
        f'<circle class="organelle" cx="106" cy="78" r="4.5" fill="#ECFDF5" opacity=".9"/>'
        f'<circle class="organelle" cx="84" cy="118" r="5" fill="#99F6E4" opacity=".7"/></g>'
        f"</g></svg></div>"
    )


# --------------------------------------------------------------------------- #
# Top bar
# --------------------------------------------------------------------------- #
BRAND_HTML = (
    '<a class="sg-brand" href="#top" data-sg-scroll="top">'
    f'<span class="mark">{icon("dna", 26)}</span>'
    '<span class="words"><span class="name">Stemgerm</span>'
    '<span class="tagline">AI safety &amp; QC lab</span></span></a>'
)

NAV_HTML = (
    '<nav class="sg-nav" aria-label="Primary navigation">'
    '<a href="#interactive-qc" data-sg-scroll="interactive-qc">Live QC</a>'
    '<a href="#modalities" data-sg-scroll="modalities">Cell lines</a>'
    '<a href="#assays" data-sg-scroll="assays">Assays</a>'
    '<a href="#about" data-sg-scroll="about">About</a>'
    "</nav>"
)


# --------------------------------------------------------------------------- #
# Hero
# --------------------------------------------------------------------------- #
def hero_html(*, sample: str, sample_meta: str, pill_text: str, tone: str,
              stats: list[tuple[str, str]] | None = None) -> str:
    """Landing hero. The cell card reflects the active sample (tone + label) once data is loaded."""
    stats = stats or [("4", "Cell lineages"), ("3", "Assay pipelines"), ("12", "Marker coverage guard")]
    stat_html = "".join(
        f'<div><b data-sg-countup="{esc(v)}">{esc(v)}</b><span>{esc(k)}</span></div>' for v, k in stats
    )
    pill_tone = tone if tone in ("safe", "caution", "risk") else "neutral"
    return (
        '<section class="sg-hero" id="top">'
        "<div>"
        '<div class="kicker"><i></i>Transcriptomic &amp; morphological QC'
        '<span class="sg-ruo-pill" style="margin-left:6px">Research use only</span></div>'
        "<h1>AI safety &amp; quality control for <em>stem cell</em> and IVG therapies</h1>"
        '<p class="lead">Screen hESC, iPSC, MSC and PGCLC lines for tumorigenicity risk, proliferation drift '
        "and marker coverage in seconds, before advancing to transplantation.</p>"
        '<div class="sg-cta-row">'
        f'<a class="sg-btn primary" href="#interactive-qc" data-sg-scroll="interactive-qc">{icon("play", 16)}'
        f"Launch interactive QC</a>"
        f'<a class="sg-btn secondary" href="#modalities" data-sg-scroll="modalities">Explore cell lines{icon("arrow-right", 16)}</a>'
        "</div>"
        f'<div class="sg-hero-stats">{stat_html}</div>'
        "</div>"
        '<div class="sg-cellcard" data-sg-tilt>'
        f'<div class="stage">{cell_svg(tone, 200, "hero")}</div>'
        '<div class="foot"><div><small>Active sample</small>'
        f"<code>{esc(sample)}</code>"
        f'<div style="font-size:12px;color:var(--st-ink-2);margin-top:2px">{esc(sample_meta)}</div></div>'
        f'<span class="sg-pill {pill_tone}">{esc(pill_text)}</span></div>'
        "</div>"
        "</section>"
    )


def workspace_head_html(tags: list[str]) -> str:
    tag_html = "".join(
        f'<span class="sg-tag">{"<i></i>" if i == 0 else ""}{esc(t)}</span>' for i, t in enumerate(tags)
    )
    return (
        '<div class="sg-ws-head" id="interactive-qc"><div>'
        "<h2>Interactive QC workspace</h2>"
        "<p>Pick a cell line and assay, load data, and read the transplant decision in real time.</p>"
        f'</div><div style="display:flex;gap:8px;flex-wrap:wrap">{tag_html}</div></div>'
    )


# --------------------------------------------------------------------------- #
# Lower sections
# --------------------------------------------------------------------------- #
_LINEAGES = [
    ("dna", "hESC / iPSC", "H1 & H9 reference (GSE75748) · OCT4, SOX2, NANOG."),
    ("bone", "MSC", "Fibroblast proxy (GSE75748) · pluripotency reactivation check."),
    ("triangle-alert", "CSCs", "MYC, BCL2, Wnt/Notch & TP53/CDKN2A/PTEN loss."),
    ("egg", "PGCLCs", "Day-3.5 hPGCLC (GSE157475) · BLIMP1, TFAP2C, SOX17."),
]
_ASSAYS = [
    ("chart-column", "Bulk RNA-seq", "Log2 CPM/TPM normalisation, z-score driver decomposition and a 12-marker coverage guard."),
    ("microscope", "scRNA-seq (pseudobulk)", "UMI count matrices pooled to log2 CPM to surface rare undifferentiated outliers."),
    ("video", "Live tracking (morphology)", "Area growth, doubling time, N/C ratio, nuclear intensity CV and migration speed."),
]
_SKILLS = [
    ("chart-column", "Bulk RNA-seq"), ("microscope", "scRNA-seq pseudobulk"), ("video", "Live-cell morphology"),
    ("activity", "Tumorigenicity scoring"), ("sliders", "Z-score decomposition"), ("cloud-download", "NCBI GEO loader"),
    ("circle-check", "12-marker coverage guard"), ("git-branch", "Wnt / Notch / MYC pathways"),
    ("layers", "Trained .pkl / .json models"), ("qr-code", "MD5 provenance"),
]


def _feature(ic: str, title: str, body: str, i: int) -> str:
    return (f'<div class="sg-feature" style="--i:{i}"><span class="fi">{icon(ic, 18)}</span>'
            f"<div><b>{esc(title)}</b><span>{esc(body)}</span></div></div>")


def sections_html() -> str:
    lineages = "".join(_feature(*x, i) for i, x in enumerate(_LINEAGES))
    assays = "".join(_feature(*x, i) for i, x in enumerate(_ASSAYS))
    skills = "".join(
        f'<span class="sg-skill" style="--i:{i}">{icon(ic, 16)}{esc(t)}</span>' for i, (ic, t) in enumerate(_SKILLS)
    )
    return (
        '<section class="sg-section sg-reveal" id="modalities"><div class="sg-split">'
        "<div><h2>Calibrated for four therapeutic cell lineages</h2>"
        '<p class="lead">Each lineage model compares your sample against curated reference cohorts to flag '
        "pluripotency retention, stromal drift or malignant transformation early.</p>"
        f'<div class="sg-grid2">{lineages}</div></div>'
        '<div id="assays"><h2>Multi-modal assay pipelines</h2>'
        '<p class="lead">Score samples with the transparent diagnostic engine or plug in a trained '
        "<code>.pkl</code> / <code>.json</code> model. Bands: &lt;35% Advance · 35–65% Review · &gt;65% Exclude.</p>"
        f'<div class="sg-stack">{assays}</div></div>'
        "</div></section>"
        '<section class="sg-section sg-reveal" id="about"><div class="sg-about">'
        '<div><span class="sg-label">About Stemgerm</span><h2>Transparent QC built for stem cell &amp; IVG labs</h2>'
        '<p class="lead">Stemgerm pairs a transparent, knowledge-based diagnostic engine with custom model support '
        "and MD5 provenance, giving researchers reproducible safety signals before moving batches forward.</p></div>"
        f'<div><span class="sg-label">Core capabilities</span><div class="sg-skills">{skills}</div></div>'
        "</div></section>"
        '<section class="sg-section sg-reveal" id="access"><div class="sg-cta">'
        "<div><h2>Validate your stem cell &amp; IVG batches with Stemgerm</h2>"
        "<p>Run it in your academic or GMP-adjacent research pipeline with synthetic presets and NCBI GEO benchmarks.</p></div>"
        f'<a class="sg-btn" href="#interactive-qc" data-sg-scroll="interactive-qc">Open the workspace{icon("arrow-right", 16)}</a>'
        "</div></section>"
    )


def footer_html(provenance: str = "") -> str:
    prov = f" · {esc(provenance)}" if provenance else ""
    return (
        '<div class="sg-footer"><span><b>Stemgerm</b> · AI safety &amp; quality control' + prov + "</span>"
        '<span style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">'
        "Research &amp; QC screening only (not for direct clinical diagnosis). Presets are synthetic."
        '<span class="sg-ruo-pill">Research use only</span></span></div>'
    )


# --------------------------------------------------------------------------- #
# Interaction script (runs in the page; idempotent across Streamlit reruns)
# --------------------------------------------------------------------------- #
_JS = r"""
<script>
(function () {
  const W = window.parent && window.parent.document ? window.parent : window;
  const doc = W.document;
  if (W.__sgStitch) { W.__sgStitch.scan(); return; }
  const reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  doc.body.classList.add('sg-armed');

  // Scroll reveal
  const io = 'IntersectionObserver' in W ? new W.IntersectionObserver((es) => {
    es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('is-visible'); io.unobserve(e.target); } });
  }, { threshold: 0.12 }) : null;

  // Count-up numbers: animate the numeric part of the text, keep prefix/suffix.
  function countUp(el) {
    if (el.__sgAnim || el.__sgDone === el.textContent.trim()) return;
    const txt = el.textContent.trim();
    const m = txt.match(/^([^0-9\-−+]*)([+\-−]?)([0-9]+(?:\.[0-9]+)?)(.*)$/);
    if (!m) { el.__sgDone = txt; return; }
    const [, pre, sign, num, post] = m;
    const target = parseFloat(num), dec = (num.split('.')[1] || '').length;
    el.__sgDone = txt;
    if (reduce || !isFinite(target)) return;
    const t0 = performance.now(), dur = 900;
    el.__sgAnim = true;
    el.__sgLast = txt;
    function tick(now) {
      // Stop if the node left the page or Streamlit replaced its text mid-animation.
      if (!el.isConnected || el.textContent !== el.__sgLast) {
        el.__sgAnim = false; el.__sgDone = null; countUp(el); return;
      }
      const p = Math.min(1, (now - t0) / dur), k = 1 - Math.pow(1 - p, 3);
      if (p < 1) {
        el.__sgLast = pre + sign + (target * k).toFixed(dec) + post;
        el.textContent = el.__sgLast; W.requestAnimationFrame(tick);
      } else { el.textContent = txt; el.__sgDone = txt; el.__sgAnim = false; }
    }
    W.requestAnimationFrame(tick);
  }

  const COUNT_SEL = '.sg-kpi-num, .sg-verdict .vm b, .sg-big, [data-sg-countup], [data-testid="stMetricValue"] div';
  function scan() {
    doc.querySelectorAll('.sg-reveal:not(.is-visible)').forEach((el) => io ? io.observe(el) : el.classList.add('is-visible'));
    doc.querySelectorAll(COUNT_SEL).forEach(countUp);
  }

  // Cursor spotlight on cards
  doc.addEventListener('pointermove', (ev) => {
    const card = ev.target.closest && ev.target.closest('div[class*="st-key-sgcard"], .sg-stat, .sg-feature');
    if (!card) return;
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', (ev.clientX - r.left) + 'px');
    card.style.setProperty('--my', (ev.clientY - r.top) + 'px');
  }, { passive: true });

  // Hero card tilt
  if (!reduce) {
    doc.addEventListener('pointermove', (ev) => {
      const card = ev.target.closest && ev.target.closest('[data-sg-tilt]');
      doc.querySelectorAll('[data-sg-tilt]').forEach((c) => { if (c !== card) c.style.transform = ''; });
      if (!card) return;
      const r = card.getBoundingClientRect();
      const x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
      card.style.transform = 'perspective(900px) rotateX(' + (-y * 7).toFixed(2) + 'deg) rotateY(' + (x * 9).toFixed(2) + 'deg) translateY(-4px)';
    }, { passive: true });
    doc.addEventListener('pointerleave', () => doc.querySelectorAll('[data-sg-tilt]').forEach((c) => c.style.transform = ''));
  }

  // Smooth in-page navigation (Streamlit scrolls an inner container, so do it by hand)
  doc.addEventListener('click', (ev) => {
    const a = ev.target.closest && ev.target.closest('a[data-sg-scroll]');
    if (!a) return;
    const el = doc.getElementById(a.getAttribute('data-sg-scroll'));
    if (!el) return;
    ev.preventDefault();
    el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
  });

  // Top bar shadow + active nav link while scrolling
  const ids = ['interactive-qc', 'modalities', 'about'];
  function onScroll() {
    const main = doc.querySelector('[data-testid="stMain"]') || doc.scrollingElement;
    const y = (main && main.scrollTop) || W.scrollY || 0;
    doc.body.classList.toggle('sg-scrolled', y > 8);
    let cur = null;
    ids.forEach((id) => { const el = doc.getElementById(id); if (el && el.getBoundingClientRect().top < 160) cur = id; });
    doc.querySelectorAll('.sg-nav a').forEach((a) => a.classList.toggle('is-active', a.getAttribute('data-sg-scroll') === cur));
  }
  doc.addEventListener('scroll', onScroll, { passive: true, capture: true });
  W.addEventListener('scroll', onScroll, { passive: true });

  // Re-scan when Streamlit re-renders
  let pend = false;
  new W.MutationObserver(() => {
    if (pend) return; pend = true;
    W.requestAnimationFrame(() => { pend = false; scan(); });
  }).observe(doc.body, { childList: true, subtree: true, characterData: true });

  W.__sgStitch = { scan };
  scan(); onScroll();
})();
</script>
"""


def render_interactions() -> None:
    """Mount the interaction script once per run (it guards itself against double init)."""
    try:
        st.html(_JS, unsafe_allow_javascript=True)
    except TypeError:  # older Streamlit without unsafe_allow_javascript: fall back to an iframe
        import streamlit.components.v1 as components
        components.html(_JS, height=0)
