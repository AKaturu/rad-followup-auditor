# Changelog

## Unreleased

- Upgraded CI and release workflows to Node 24-compatible immutable action revisions.
- Pinned every GitHub Action dependency to an immutable commit SHA.
- Added a distribution-metadata contract test to prevent package-version drift.
### Added

- Synthetic 300-report validation benchmark corpus.
- Validation runner with accuracy, precision, recall, F1, category summaries, and confusion matrix outputs.
- Validation benchmark documentation under `docs/validation/`.
- JSON extraction, summary, and stats outputs for CLI/dashboard workflows.
- Custom recommendation regex and false-positive exclude-list support.
- Streamlit AppTest coverage for the synthetic dashboard workflow.
- PEP 561 typing metadata and Python 3.13 CI coverage.

### Improved

- Use installed-package imports in the dashboard and autoescape all HTML report values.
- Replace blanket mypy import suppression with targeted optional-library overrides.
- Correct author attribution and modernize SPDX package metadata.

- Finding-context extraction now strips section labels and trailing recommendation phrases.

## 0.1.0 - 2026-06-28

### Added

- Pattern-based follow-up recommendation extraction from free-text radiology reports
- Negation handling (direct negation, finding negation, clinical correlation)
- Modality extraction with canonical mapping (CT, MRI, US, PET, etc.)
- Time interval extraction and normalization (numeric and named intervals)
- Anatomic region extraction and urgency classification (routine, urgent)
- Confidence scoring (high/medium/low) and review-required flagging
- Synthetic radiology report generator with 10 templates
- CLI commands (demo, extract, report, serve)
- Streamlit dashboard with interactive review and CSV download
- HTML report with optional PDF export (WeasyPrint + fpdf2 fallback)
- Native desktop release packaging (Windows, macOS, Linux)
- GitHub Actions CI (lint, type check, test, demo smoke)
- Full test suite (extraction, negation, normalizer, synthetic data)
- Reproducible README demo media generation
