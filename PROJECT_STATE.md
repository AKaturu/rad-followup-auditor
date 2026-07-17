# PROJECT_STATE

## Project Overview

### Project Name
Open-i real-world report validation

### Goal
Evaluate recommendation extraction on a public, de-identified real-world radiology-report corpus without committing or redistributing report text.

### Current Status
Validation complete; implementation and aggregate evidence are ready for review.

## Completed Features

### Feature: License-enforcing Open-i importer

#### Validation
Processed all 3,955 XML records from the official NLM archive. The importer accepted 3,927 records containing report text and verified the expected open-access CC BY-NC-ND 4.0 metadata on every imported record.

#### Tests Added
`tests/test_openi_public_corpus.py` covers normalized import, license rejection, duplicate-ID rejection, aggregate privacy, and false-positive modality/comparison language.

### Feature: Aggregate-only public-corpus evaluation

#### Validation
Processed 3,927 reports and published aggregate counts only. No report IDs, report text, row-level predictions, or modified excerpts are included in tracked evidence.

#### Tests Added
The aggregate evaluator test asserts private IDs and text cannot appear in serialized metrics.

### Feature: Real-world false-positive correction

#### Validation
Removed standalone modality names and comparison phrases as recommendation triggers. The Open-i candidate rate changed from an implausible 90.8% to 11.6%, while synthetic regression tests remain the public oracle.

#### Tests Added
Added explicit cases for routine chest-radiograph wording and comparison-only wording.

## Current Work

### Active Feature
None.

### Progress
Implementation, evidence generation, and documentation are complete.

### Remaining Work
Run full CI, review the diff for private-data leakage, commit, push, open a PR, and close issue #2 after merge.

## Next Actions

1. Run the complete test, lint, format, and type-check gates.
2. Confirm ignored external data is absent from Git status and tracked diffs.
3. Submit and merge the reviewed change.

## Risks

### Open Questions
None.

### Known Issues
The corpus is unlabeled for this extraction task, so aggregate yield cannot establish accuracy.

### Technical Concerns
CC BY-NC-ND 4.0 prohibits publishing modified report text; local source data and row-level output must remain untracked.

## Resume Instructions

Use the commands in `docs/EXTERNAL_DATA_EVALUATION.md` to reproduce the local evaluation. Run `pytest`, Ruff, and MyPy before submitting. Never add files under `external_data/` to Git.
