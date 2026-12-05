"""Robustness, fallback and export tests for the Stemgerm predictor (no network needed)."""
import gzip
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import predictor as P  # noqa: E402


def run(key):
    data, label, ct, assay = P.preset_csv_bytes(key)
    return P.analyse_csv(data, assay, ct), label


# --------------------------------------------------------------------------- presets
def test_normal_preset_is_high_confidence_and_mostly_advance():
    out, label = run("normal")
    assert label.startswith("Demo:") and "synthetic" in label
    assert out["coverage"]["confidence"] == "High" and out["coverage"]["fraction"] == 1.0
    labels = {r.sample: r.risk_label for r in out["results"]}
    assert labels["iPSC_line_A"] == "Safe Growth"
    assert out["model_status"]["engine"] == "fallback"


def test_high_risk_csc_preset_is_excluded():
    out, _ = run("csc")
    sl = P.shortlist(out["results"], out["z"])
    assert (sl["decision"] == "Exclude").all()
    assert not sl["shortlisted"].any()
    assert all(r.risk_score >= 65 and r.proliferation_score > 60 for r in out["results"])


def test_partial_marker_preset_never_crashes_and_reports_coverage():
    out, _ = run("partial")
    cov = out["coverage"]
    assert cov["present"] < cov["total"] and cov["missing"]
    assert cov["confidence"] in {"Moderate", "Low"}
    assert {"NANOG", "CCND1"} <= set(out["missing"])
    for r in out["results"]:
        assert 0 <= r.risk_score <= 100 and 0 <= r.proliferation_score <= 100
        assert r.confidence == cov["confidence"]


def test_batch_preset_shortlist_ranks_and_explains():
    out, _ = run("batch")
    sl = P.shortlist(out["results"], out["z"])
    assert len(sl) == len(out["results"]) >= 8
    assert list(sl["rank"]) == list(range(1, len(sl) + 1))
    assert sl["risk_score"].is_monotonic_increasing
    assert sl["shortlisted"].sum() >= 1 and (sl["decision"] == "Exclude").sum() >= 1
    assert sl["reason"].map(bool).all()


@pytest.mark.parametrize("key", list(P.DEMO_PRESETS))
def test_every_preset_has_ui_metadata(key):
    spec = P.DEMO_PRESETS[key]
    assert spec["label"] and spec["detail"] and spec["cell_type"] in P.CELL_TYPES and spec["assay"] in P.ASSAYS


# --------------------------------------------------------------------------- missing markers
def test_single_marker_is_insufficient_but_scored():
    out = P.analyse_csv(b"gene,S1\nMKI67,900\n")
    assert out["coverage"]["confidence"] == "Insufficient"
    r = out["results"][0]
    assert 0 <= r.risk_score <= 100


def test_coverage_summary_levels():
    genes = [f"G{i}" for i in range(10)]
    assert P.coverage_summary(genes, [])["confidence"] == "High"
    assert P.coverage_summary(genes, genes[:3])["confidence"] == "Moderate"
    assert P.coverage_summary(genes, genes[:6])["confidence"] == "Low"
    assert P.coverage_summary(genes, genes[:9])["confidence"] == "Insufficient"


# --------------------------------------------------------------------------- malformed / empty
@pytest.mark.parametrize("payload", [b"", b"   \n\n", b"#only comments\n", b"gene\n", b"just one line"])
def test_empty_or_headless_input_raises_readable_valueerror(payload):
    with pytest.raises(ValueError) as ei:
        P.analyse_csv(payload)
    assert str(ei.value) and "Traceback" not in str(ei.value)


def test_no_known_markers_raises_valueerror():
    with pytest.raises(ValueError):
        P.analyse_csv(b"gene,S1,S2\nFOO1,1,2\nBAR2,3,4\n")


def test_unknown_cell_type_raises():
    data, *_ = P.preset_csv_bytes("normal")
    with pytest.raises(ValueError):
        P.analyse_csv(data, "bulk", "not_a_cell_type")


def test_corrupt_gzip_raises_valueerror():
    blob = gzip.compress(b"gene,S1\nMKI67,5\nMYC,3\n")[:-12]
    with pytest.raises(ValueError, match="corrupted"):
        P.read_table(blob)


@pytest.mark.parametrize("sep", [",", "\t", ";"])
def test_separator_sniffing_bom_and_text_values(sep):
    text = "﻿gene{0}S1{0}S2\nMKI67{0}900{0}n/a\nMYC{0}inf{0}40\nPOU5F1{0}100{0}120\n".format(sep)
    out = P.analyse_csv(text.encode("utf-8"))
    assert [r.sample for r in out["results"]] == ["S1", "S2"]


def test_negative_and_already_log_values_handled():
    mat = P.parse_expression_csv(b"gene,S1,S2\nMKI67,8.1,-0.5\nMYC,7.2,6.9\nPOU5F1,11,10.5\nSOX2,9,9.4\n")
    log_mat, note = P.to_log2(mat)
    assert log_mat.notna().all().all() and isinstance(note, str)


# --------------------------------------------------------------------------- live-cell imaging
def test_imaging_aliases_and_spatial_spread():
    csv = (b"track_id,segmented_area,spatial_spread,mean_intensity_au,speed_um_min,division_rate\n"
           b"T1,310,16,1200,0.5,0.04\nT2,900,70,400,2.8,0.002\n")
    out = P.analyse_csv(csv, "imaging", "pluripotent")
    assert "cell_area_um2" not in out["missing"] and "spatial_spread_um" not in out["missing"]
    by = {r.sample: r for r in out["results"]}
    assert by["T2"].risk_score > by["T1"].risk_score


# --------------------------------------------------------------------------- GEO fallback
def _offline(*_a, **_k):
    raise P.GeoFetchError("Could not reach NCBI GEO (offline test)")


@pytest.mark.parametrize("acc", sorted(P.GEO_FALLBACK))
def test_geo_fallback_for_suggested_accessions(monkeypatch, acc):
    monkeypatch.setattr(P, "fetch_ncbi_accession_data", _offline)
    ds = P.load_geo_dataset(acc)
    assert ds.fallback and ds.accession == acc
    assert "fallback" in ds.note.lower() or "offline" in ds.note.lower()
    out = P.analyse_csv(ds.to_csv_bytes(), "bulk", P.GEO_FALLBACK[acc]["cell_type"])
    assert out["results"]


def test_geo_unknown_accession_still_raises(monkeypatch):
    monkeypatch.setattr(P, "fetch_ncbi_accession_data", _offline)
    with pytest.raises(P.GeoFetchError):
        P.load_geo_dataset("GSE1")


def test_geo_fallback_can_be_disabled(monkeypatch):
    monkeypatch.setattr(P, "fetch_ncbi_accession_data", _offline)
    with pytest.raises(P.GeoFetchError):
        P.load_geo_dataset("GSE75748", allow_fallback=False)


def test_geo_unexpected_error_is_wrapped(monkeypatch):
    def boom(*_a, **_k):
        raise RuntimeError("parser exploded")
    monkeypatch.setattr(P, "fetch_ncbi_accession_data", boom)
    assert P.load_geo_dataset("GSE36552").fallback
    with pytest.raises(P.GeoFetchError):
        P.load_geo_dataset("GSE99999")


# --------------------------------------------------------------------------- model status & exports
def test_model_status_reports_fallback_and_trained(tmp_path):
    assert P.model_status(None)["engine"] == "fallback"
    out, _ = run("normal")
    assert out["model_status"]["loaded"] is False


def test_exports_carry_disclaimer_coverage_and_md5():
    out, label = run("partial")
    data, *_ = P.preset_csv_bytes("partial")
    sig = P.data_signature(data)
    payload = P.verification_payload(out["results"][0], sig, label)
    assert payload["notice"] == P.DISCLAIMER and payload["md5"] == sig and len(sig) == 32
    assert payload["confidence"] == out["coverage"]["confidence"]
    json.dumps(payload)  # QR payload must be JSON-serialisable
    rep = P.full_report(out["results"], sig, label, out["transform"])
    assert rep["disclaimer"] == P.DISCLAIMER and rep["shortlist"] and rep["coverage"]
    json.dumps(rep, default=str)
    csv = P.report_csv(out["results"])
    df = pd.read_csv(pd.io.common.StringIO(csv))
    assert (df["disclaimer"] == P.DISCLAIMER).all() and "confidence" in df
    assert P.report_csv([]) == ""
    assert "Not for Direct Clinical Diagnosis" in P.DISCLAIMER


def test_qr_png_is_png():
    out, label = run("normal")
    png = P.qr_png(P.verification_payload(out["results"][0], "0" * 32, label))
    assert png[:8] == b"\x89PNG\r\n\x1a\n"


def test_offline_env_switch_uses_fallback(monkeypatch):
    monkeypatch.setenv("STEMGERM_OFFLINE", "1")
    monkeypatch.setattr(P, "fetch_ncbi_accession_data", lambda *a, **k: pytest.fail("network used"))
    assert P.load_geo_dataset("GSE157475").fallback
