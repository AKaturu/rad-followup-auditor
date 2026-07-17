"""Run aggregate-only extraction evaluation on a private report CSV."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from rad_followup_auditor.config import (
    COL_CONFIDENCE,
    COL_HAS_EXPLICIT_RECOMMENDATION,
    COL_INTERVAL_VALUE,
    COL_IS_NEGATED,
    COL_RECOMMENDED_MODALITY,
    COL_REPORT_ID,
    COL_REPORT_TEXT,
    COL_REVIEW_REQUIRED,
)
from rad_followup_auditor.extraction import extract_all


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def aggregate(corpus_path: Path, source_archive: Path) -> dict[str, Any]:
    corpus = pd.read_csv(corpus_path, dtype=str, keep_default_na=False)
    required = {COL_REPORT_ID, COL_REPORT_TEXT}
    missing = sorted(required - set(corpus.columns))
    if missing:
        raise ValueError(f"Corpus is missing required columns: {', '.join(missing)}")
    if corpus[COL_REPORT_ID].duplicated().any():
        raise ValueError("Corpus contains duplicate report IDs")

    extracted = extract_all(corpus[[COL_REPORT_ID, COL_REPORT_TEXT]])
    total = len(extracted)
    candidates = extracted[COL_HAS_EXPLICIT_RECOMMENDATION].astype(bool)
    candidate_rows = extracted[candidates]
    modalities = (
        candidate_rows[COL_RECOMMENDED_MODALITY]
        .dropna()
        .astype(str)
        .loc[lambda values: values.str.len() > 0]
        .value_counts()
        .sort_index()
    )
    confidence = extracted[COL_CONFIDENCE].fillna("missing").astype(str).value_counts().sort_index()

    return {
        "corpus": {
            "name": "Open-i Indiana University Chest X-ray Collection",
            "source_url": "https://openi.nlm.nih.gov/imgs/collections/NLMCXR_reports.tgz",
            "license": "CC BY-NC-ND 4.0",
            "archive_sha256": sha256(source_archive),
        },
        "reports_processed": total,
        "reports_with_explicit_recommendation": int(candidates.sum()),
        "explicit_recommendation_rate": _rate(int(candidates.sum()), total),
        "reports_flagged_for_review": int(extracted[COL_REVIEW_REQUIRED].astype(bool).sum()),
        "review_required_rate": _rate(
            int(extracted[COL_REVIEW_REQUIRED].astype(bool).sum()), total
        ),
        "reports_classified_as_negated": int(extracted[COL_IS_NEGATED].astype(bool).sum()),
        "candidate_reports_with_modality": int(
            candidate_rows[COL_RECOMMENDED_MODALITY].notna().sum()
        ),
        "candidate_reports_with_interval": int(candidate_rows[COL_INTERVAL_VALUE].notna().sum()),
        "candidate_modality_counts": {str(key): int(value) for key, value in modalities.items()},
        "confidence_counts": {str(key): int(value) for key, value in confidence.items()},
        "claims_boundary": (
            "Unlabeled public-corpus extraction yield; not sensitivity, specificity, or clinical accuracy."
        ),
    }


def _rate(numerator: int, denominator: int) -> float:
    return numerator / denominator if denominator else 0.0


def render_markdown(metrics: dict[str, Any]) -> str:
    corpus = metrics["corpus"]
    lines = [
        "# Open-i Public Corpus Evaluation",
        "",
        "## Provenance and handling",
        "",
        f"- Collection: {corpus['name']}",
        f"- Source: {corpus['source_url']}",
        f"- License: {corpus['license']}",
        f"- Source archive SHA-256: `{corpus['archive_sha256']}`",
        "- Original XML, normalized report text, and row-level predictions were processed locally and are not committed.",
        "- Only aggregate, non-identifying extraction counts are published here.",
        "",
        "## Aggregate extraction results",
        "",
        f"- Reports processed: {metrics['reports_processed']}",
        (
            "- Reports with an explicit recommendation candidate: "
            f"{metrics['reports_with_explicit_recommendation']} "
            f"({metrics['explicit_recommendation_rate']:.3%})"
        ),
        (
            f"- Reports flagged for review: {metrics['reports_flagged_for_review']} "
            f"({metrics['review_required_rate']:.3%})"
        ),
        f"- Reports classified as negated: {metrics['reports_classified_as_negated']}",
        f"- Candidate reports with a modality: {metrics['candidate_reports_with_modality']}",
        f"- Candidate reports with an interval: {metrics['candidate_reports_with_interval']}",
        "",
        "### Candidate modality counts",
        "",
        "| Modality | Count |",
        "|---|---:|",
    ]
    lines.extend(
        f"| {modality} | {count} |"
        for modality, count in metrics["candidate_modality_counts"].items()
    )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            metrics["claims_boundary"],
            "The corpus has no project-specific gold annotations, so these aggregates establish real-world wording exposure and extraction yield only. Synthetic fixtures remain the public regression oracle.",
            "",
        ]
    )
    return "\n".join(lines)


def write_outputs(metrics: dict[str, Any], json_path: Path, markdown_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(metrics, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(metrics), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus_csv", type=Path)
    parser.add_argument("source_archive", type=Path)
    parser.add_argument("metrics_json", type=Path)
    parser.add_argument("report_markdown", type=Path)
    args = parser.parse_args()
    metrics = aggregate(args.corpus_csv, args.source_archive)
    write_outputs(metrics, args.metrics_json, args.report_markdown)
    print(json.dumps(metrics, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
