"""Streamlit AppTest smoke tests: both apps render every main path without exceptions."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
import predictor as P  # noqa: E402


def _app(path):
    at = AppTest.from_file(str(ROOT / path), default_timeout=90)
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_main_app_default_render():
    at = _app("app.py")
    html = " ".join(m.value for m in at.markdown)
    assert "sg-gauge" in html and "Candidate cell shortlisting" in html


@pytest.mark.parametrize("key", list(P.DEMO_PRESETS))
def test_main_app_each_demo_preset(key):
    at = _app("app.py")
    at.button(key=f"btn_preset_{key}").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state.preset_key == key
    html = " ".join(m.value for m in at.markdown)
    assert "Coverage" in html


def test_main_app_geo_offline_fallback(monkeypatch):
    monkeypatch.setenv("STEMGERM_OFFLINE", "1")
    at = _app("app.py")
    at.session_state.geo_input = "GSE75748"
    at.session_state.fetch_now = True
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state.geo["fallback"] is True
    assert "offline fallback" in at.session_state.source
    assert at.session_state.geo_notice


def test_longevity_app_all_screens():
    at = _app("longevity/app.py")
    for key in ("activity", "analytics", "profile", "home"):
        at.button(key=f"navbtn_{key}").click().run()
        assert not at.exception, (key, [e.value for e in at.exception])
