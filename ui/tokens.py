"""Design tokens. Owner: Terminal Agent. Raw hex values belong here only (plan §6.1).

Clinical-genomics white theme: #FFFFFF / #F8FAFC surfaces, 1px #E2E8F0 hairlines, teal
#0D9488 primary with emerald #059669 for "safe", and semantic green / amber / red risk colours.
Mirrored as CSS custom properties in ``ui/css/stitch.css`` (keep both in step).
"""

from __future__ import annotations

NAVY = "#0F172A"          # ink (headings)
INK = "#0F172A"
BODY = "#475569"          # slate-600, body text
MUTED = "#64748B"         # slate-500, secondary text
LIGHT_MUTED = "#94A3B8"   # slate-400, axis ticks
BORDER = "#E2E8F0"        # slate-200, hairlines & chart grids
SURFACE = "#FFFFFF"
SURFACE_2 = "#F8FAFC"
PRIMARY = "#0D9488"       # teal-600
PRIMARY_DARK = "#0F766E"  # teal-700
PRIMARY_SOFT = "#F0FDFA"  # teal-50
SECONDARY = "#0284C7"     # sky-600: proliferation series (kept distinct from "safe" green)
CYAN = "#0891B2"
ACCENT = "#B45309"
ROSE = "#E11D48"          # risk accent for curves
GREEN = "#059669"         # emerald-600
GREEN_DARK = "#047857"
TEAL = "#14B8A6"
STATUS = {"safe": "#047857", "caution": "#B45309", "risk": "#BE123C", "neutral": "#64748B"}
STATUS_BG = {"safe": "#ECFDF5", "caution": "#FFFBEB", "risk": "#FFF1F2", "neutral": "#F8FAFC"}
STATUS_FILL = {"safe": "#059669", "caution": "#D97706", "risk": "#E11D48", "neutral": "#94A3B8"}
BAND_KEY = {"Safe Growth": "safe", "Moderate Risk": "caution", "High Risk": "risk"}
DECISION_KEY = {"Advance": "safe", "Review": "caution", "Exclude": "risk"}
CONFIDENCE_KEY = {"High": "safe", "Moderate": "caution", "Low": "risk", "Insufficient": "risk"}
