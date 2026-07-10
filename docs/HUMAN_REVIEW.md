# Human Review and Agreement Workflow

Use this workflow when moving beyond synthetic benchmarks into public or institutionally governed report corpora. The goal is to separate software regression tests from reviewer-adjudicated validation evidence.

## Governed Corpus Eligibility

Define the cohort before extraction and retain the selection log outside the Git checkout.

- Include finalized radiology report text that is de-identified or handled in an approved local environment, with a documented date range, modality scope, and sampling method.
- Exclude duplicate reports, preliminary drafts, addenda without a complete report, non-radiology notes, and reports that lack the approved de-identification/governance status.
- Keep a separate count and reason for every exclusion. Do not place raw text, identifiers, accession numbers, or reviewer notes in this repository.

## Reviewer and Adjudication Fields

Reviewers work independently before seeing each other's labels. The generated template contains:

- `has_followup`: `yes`, `no`, or `uncertain`.
- `urgency`: `routine`, `urgent`, `STAT`, `none`, or `uncertain`.
- `interval_present`: `yes`, `no`, or `uncertain`.
- `notes`: local rationale or ambiguity notes.
- `adjudication_status`: `pending`, `agreement`, `adjudicated`, or `excluded`.
- `adjudicated_by` and `adjudication_notes`: completed only after the independent-review phase.

## Create Reviewer Templates

Run extraction first:

```bash
rad-followup-auditor extract --csv reports.csv --output outputs/extract
```

Create one label file per reviewer:

```bash
rad-followup-auditor review-template \
  outputs/extract/extracted_results.csv reviewer_a.csv --reviewer-id A

rad-followup-auditor review-template \
  outputs/extract/extracted_results.csv reviewer_b.csv --reviewer-id B
```

Reviewers should independently label:

- `has_followup`
- `urgency`
- `interval_present`
- free-text `notes` for uncertain cases

Set every row to `pending` until both reviewers have completed their labels. Mark matching labels as `agreement`; send disagreements to an adjudicator and mark them `adjudicated`. Use `excluded` only with a documented cohort-exclusion reason.

Do not commit report text, reviewer labels, or local review exports unless the corpus is public, de-identified, and approved for redistribution.

## Compute Agreement

```bash
rad-followup-auditor reviewer-agreement \
  reviewer_a.csv reviewer_b.csv reviewer_agreement.json
```

The output reports per-field observed agreement, expected agreement, Cohen's kappa, and compact confusion counts. Use this before final adjudication so the manuscript can distinguish tool performance from reviewer disagreement.

After adjudication, evaluate the extractor against the adjudicated reference standard. Report binomial sensitivity, precision, and accuracy with 95% Wilson confidence intervals, along with the reviewer-agreement results. Keep those clinical-validation outputs distinct from the checked-in synthetic benchmark.

## Publication Guardrails

- Synthetic benchmark scores are regression evidence, not clinical validation.
- Public-data labels should be sampled and adjudicated before strong performance claims.
- Report inter-rater reliability before reporting final adjudicated tool metrics.
- Keep raw reports and reviewer notes in the governed validation workspace, not in Git.
