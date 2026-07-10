"""Synthetic wording coverage for common follow-up recommendation variants.

These are public-safe fixtures, not claims about clinical performance on an
institutional corpus. They keep expanded phrase handling from regressing while
external, reviewer-adjudicated validation remains separate.
"""

from __future__ import annotations

import pytest

from rad_followup_auditor.extraction import ExtractionEngine


@pytest.mark.parametrize(
    (
        "case_id",
        "impression",
        "has_recommendation",
        "modality",
        "interval",
        "negated",
        "review_required",
    ),
    [
        ("advise_ct", "Advise CT chest in 3 months.", True, "CT", 3.0, False, False),
        (
            "please_obtain_mri",
            "Please obtain MRI abdomen in 6 months.",
            True,
            "MRI",
            6.0,
            False,
            False,
        ),
        (
            "repeat_ultrasound",
            "Repeat ultrasound of the thyroid in 12 months.",
            True,
            "Ultrasound",
            12.0,
            False,
            False,
        ),
        (
            "reevaluate_ldct",
            "Re-evaluate with low-dose CT chest annually.",
            True,
            "CT",
            1.0,
            False,
            False,
        ),
        (
            "short_interval_mammogram",
            "Short-interval diagnostic mammogram in 6 months is recommended.",
            True,
            "Mammography",
            6.0,
            False,
            False,
        ),
        ("return_for_ct", "Return for CT chest in 3 months.", True, "CT", 3.0, False, False),
        (
            "dedicated_ct",
            "Dedicated adrenal CT should be obtained in 12 months.",
            True,
            "CT",
            12.0,
            False,
            False,
        ),
        (
            "contrast_mri",
            "Contrast-enhanced MRI abdomen is warranted in 6 months.",
            True,
            "MRI",
            6.0,
            False,
            False,
        ),
        (
            "continued_surveillance",
            "Continued surveillance CT chest in 12 months.",
            True,
            "CT",
            12.0,
            False,
            False,
        ),
        (
            "imaging_surveillance",
            "Imaging surveillance with MRI in 1 year.",
            True,
            "MRI",
            1.0,
            False,
            False,
        ),
        ("pet_ct", "Follow-up PET/CT within 4 weeks.", True, "PET/CT", 4.0, False, False),
        (
            "further_characterization",
            "Further characterization with MRI in 3 months.",
            True,
            "MRI",
            3.0,
            False,
            False,
        ),
        (
            "repeat_imaging",
            "Repeat imaging with CT chest in 6 months.",
            True,
            "CT",
            6.0,
            False,
            False,
        ),
        (
            "chest_radiograph",
            "Chest radiograph in 6 weeks is recommended.",
            True,
            "X-ray",
            6.0,
            False,
            False,
        ),
        ("plain_film", "A plain film in 2 weeks is advised.", True, "X-ray", 2.0, False, False),
        (
            "document_stability",
            "CT chest to document stability in 6 months.",
            True,
            "CT",
            6.0,
            False,
            False,
        ),
        ("sonogram", "Follow-up sonogram at 8 weeks.", True, "Ultrasound", 8.0, False, False),
        ("mrcp", "MRCP in 6 months is recommended.", True, "MRCP", 6.0, False, False),
        ("cta", "Reimaging with CTA chest in 2 weeks is advised.", True, "CTA", 2.0, False, False),
        (
            "nuclear_medicine",
            "Nuclear medicine bone scan in 1 year is suggested.",
            True,
            "Nuclear Medicine",
            1.0,
            False,
            False,
        ),
        (
            "negated_dedicated_ct",
            "No dedicated CT follow-up is required.",
            False,
            None,
            None,
            True,
            False,
        ),
        (
            "negated_not_warranted",
            "Additional imaging is not warranted.",
            False,
            None,
            None,
            True,
            False,
        ),
        (
            "negated_ultrasound",
            "No follow-up ultrasound is necessary.",
            False,
            None,
            None,
            True,
            False,
        ),
        (
            "negated_no_indication",
            "There is no indication for further evaluation.",
            False,
            None,
            None,
            True,
            False,
        ),
        (
            "clinical_correlation",
            "Clinical correlation is suggested.",
            False,
            None,
            None,
            False,
            True,
        ),
        (
            "clinical_team_followup",
            "Clinical follow-up with the treating team is advised.",
            False,
            None,
            None,
            False,
            False,
        ),
        (
            "oncology_discretion",
            "Follow-up at the discretion of oncology.",
            False,
            None,
            None,
            False,
            False,
        ),
        ("ambiguous_evaluation", "Consider further evaluation.", True, None, None, False, True),
    ],
)
def test_synthetic_phrase_coverage(
    case_id: str,
    impression: str,
    has_recommendation: bool,
    modality: str | None,
    interval: float | None,
    negated: bool,
    review_required: bool,
) -> None:
    result = ExtractionEngine().extract_report(
        f"FINDINGS: Synthetic test finding. IMPRESSION: {impression}",
        report_id=case_id,
    )

    assert result.has_explicit_recommendation is has_recommendation
    assert result.is_negated is negated
    assert result.review_required is review_required
    assert result.recommended_modality == modality
    assert result.interval_value == interval
