from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_script(name: str):
    path = ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_xml(path: Path, *, report_id: str = "CXR-TEST", license_url: str | None = None) -> None:
    url = license_url or "http://creativecommons.org/licenses/by-nc-nd/4.0/"
    path.write_text(
        f"""<?xml version="1.0" encoding="utf-8"?>
<eCitation>
  <uId id="{report_id}"/>
  <licenseType>open-access</licenseType>
  <licenseURL>{url}</licenseURL>
  <MedlineCitation><Article><Abstract>
    <AbstractText Label="FINDINGS">Synthetic finding text.</AbstractText>
    <AbstractText Label="IMPRESSION">Recommend CT chest in 6 months.</AbstractText>
  </Abstract></Article></MedlineCitation>
</eCitation>
""",
        encoding="utf-8",
    )


def test_importer_writes_private_normalized_csv(tmp_path: Path) -> None:
    importer = _load_script("import_openi_reports")
    xml_dir = tmp_path / "xml"
    xml_dir.mkdir()
    _write_xml(xml_dir / "one.xml")
    output = tmp_path / "reports.csv"

    assert importer.write_csv(xml_dir, output) == 1
    frame = pd.read_csv(output, dtype=str)
    assert frame.loc[0, "report_id"] == "CXR-TEST"
    assert frame.loc[0, "report_text"] == (
        "FINDINGS: Synthetic finding text.\nIMPRESSION: Recommend CT chest in 6 months."
    )
    assert frame.loc[0, "source_license"] == "CC BY-NC-ND 4.0"


def test_importer_rejects_unexpected_license(tmp_path: Path) -> None:
    importer = _load_script("import_openi_reports")
    path = tmp_path / "report.xml"
    _write_xml(path, license_url="https://example.invalid/license")

    with pytest.raises(ValueError, match="Unexpected Open-i license"):
        importer.parse_report(path)


def test_aggregate_evaluation_emits_no_report_text_or_ids(tmp_path: Path) -> None:
    evaluator = _load_script("evaluate_public_corpus")
    corpus = tmp_path / "reports.csv"
    pd.DataFrame(
        [
            {
                "report_id": "PRIVATE-1",
                "report_text": "FINDINGS: Nodule. IMPRESSION: Recommend CT chest in 6 months.",
            },
            {
                "report_id": "PRIVATE-2",
                "report_text": "FINDINGS: Clear lungs. IMPRESSION: No follow-up imaging needed.",
            },
        ]
    ).to_csv(corpus, index=False)
    archive = tmp_path / "source.tgz"
    archive.write_bytes(b"source archive fixture")

    metrics = evaluator.aggregate(corpus, archive)
    serialized = evaluator.json.dumps(metrics)

    assert metrics["reports_processed"] == 2
    assert metrics["reports_with_explicit_recommendation"] == 1
    assert metrics["corpus"]["archive_sha256"] == evaluator.sha256(archive)
    assert "PRIVATE-1" not in serialized
    assert "Nodule" not in serialized
    assert "not sensitivity" in metrics["claims_boundary"]


def test_aggregate_rejects_duplicate_report_ids(tmp_path: Path) -> None:
    evaluator = _load_script("evaluate_public_corpus")
    corpus = tmp_path / "reports.csv"
    pd.DataFrame(
        [
            {"report_id": "DUP", "report_text": "First"},
            {"report_id": "DUP", "report_text": "Second"},
        ]
    ).to_csv(corpus, index=False)
    archive = tmp_path / "source.tgz"
    archive.write_bytes(b"archive")

    with pytest.raises(ValueError, match="duplicate report IDs"):
        evaluator.aggregate(corpus, archive)


def test_modality_and_comparison_language_are_not_recommendations() -> None:
    from rad_followup_auditor.extraction import ExtractionEngine

    engine = ExtractionEngine()
    routine_exam = engine.extract_report(
        "FINDINGS: PA and lateral chest radiographs. IMPRESSION: Clear lungs."
    )
    comparison = engine.extract_report(
        "FINDINGS: Stable compared to prior examination. IMPRESSION: No acute disease."
    )

    assert not routine_exam.has_explicit_recommendation
    assert not comparison.has_explicit_recommendation
