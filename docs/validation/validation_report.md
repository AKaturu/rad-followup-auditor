# Validation Benchmark Report

## Scope

This report summarizes a deterministic synthetic benchmark corpus. It is useful for regression testing and method transparency, but it does not replace a human-adjudicated clinical validation study.

The corpus is checked in at `tests/data/validation_reports.csv`. It includes single, multiple, negated, vague, urgent, unconventional, and clinical-only follow-up scenarios. A separate 28-case synthetic phrase-coverage suite protects expanded wording behavior without making clinical-performance claims.

## Reproduce

```bash
python scripts/build_validation_corpus.py
python scripts/run_validation.py tests/data/validation_reports.csv outputs/validation
```

## Overall Metrics

- Reports: 300
- Exact all-field match: 0.250
- Macro field accuracy: 0.808
- Recommendation sensitivity: 1.000 (95% CI 0.984-1.000)
- Recommendation precision: 0.996 (95% CI 0.977-0.999)
- Recommendation F1: 0.998

## Field Metrics

| Field | Accuracy | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|---:|
| finding | 0.807 | 0.758 | 0.762 | 0.760 | 239 |
| recommended_modality | 1.000 | 1.000 | 1.000 | 1.000 | 239 |
| interval_value | 0.997 | 1.000 | 0.995 | 0.997 | 199 |
| interval_unit | 0.997 | 1.000 | 0.995 | 0.997 | 199 |
| urgency | 0.520 | 0.989 | 0.381 | 0.550 | 231 |
| anatomic_region | 0.710 | 0.637 | 0.640 | 0.639 | 239 |
| has_explicit_recommendation | 0.997 | 0.997 | 0.997 | 0.997 | 300 |
| is_negated | 0.990 | 0.990 | 0.990 | 0.990 | 300 |
| review_required | 0.817 | 0.817 | 0.817 | 0.817 | 300 |

## Category Breakdown

| Category | Reports | Exact Match | Recommendation F1 |
|---|---:|---:|---:|
| false_positive_clinical | 16 | 0.000 | 0.000 |
| multiple_recommendations | 45 | 0.000 | 1.000 |
| negated_recommendation | 45 | 0.978 | 0.000 |
| single_recommendation | 90 | 0.000 | 1.000 |
| typo_unconventional | 24 | 0.292 | 1.000 |
| urgent_language | 40 | 0.600 | 1.000 |
| vague_interval | 40 | 0.000 | 1.000 |

## Recommendation Confusion Matrix

| Gold | Predicted | Count |
|---|---|---:|
| false | false | 60 |
| false | true | 1 |
| true | false | 0 |
| true | true | 239 |

## Interpretation

Recommendation detection is measured on a synthetic corpus and should be treated as regression evidence only. Finding-context, urgency, anatomic-region, and review-required fields remain intentionally conservative and require human review when ambiguous.

## Limitations

- The checked-in corpus is synthetic and cannot support clinical performance claims.
- The current engine extracts one primary recommendation per report.
- Finding matching is strict string matching against a normalized context phrase.
- External validation should use de-identified reports with independent human review.
- Confidence intervals quantify synthetic-corpus uncertainty; they do not generalize to clinical practice.
