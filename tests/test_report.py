from pathlib import Path

import pandas as pd

from rad_followup_auditor.analysis import AnalysisOutput
from rad_followup_auditor.report import generate_report


def test_html_report_escapes_extracted_values(tmp_path: Path) -> None:
    attack = '<script>alert("x")</script>'
    analysis = AnalysisOutput(
        raw=pd.DataFrame(),
        extracted=pd.DataFrame(
            [
                {
                    "report_id": attack,
                    "finding": attack,
                    "recommended_modality": "CT",
                    "interval_value": 6,
                    "interval_unit": "months",
                    "urgency": "routine",
                    "anatomic_region": "chest",
                    "confidence": "high",
                    "review_required": False,
                }
            ]
        ),
        summary=pd.DataFrame([{"metric": attack, "value": 1}]),
        stats={
            "total": 1,
            "with_recommendations": 1,
            "recommendation_rate": 100.0,
            "negated": 0,
            "negation_rate": 0.0,
            "review_required": 0,
        },
    )

    artifacts = generate_report(analysis, tmp_path, include_pdf=False)
    html = artifacts.html.read_text(encoding="utf-8")

    assert attack not in html
    assert "&lt;script&gt;" in html
