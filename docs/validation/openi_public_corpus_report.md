# Open-i Public Corpus Evaluation

## Provenance and handling

- Collection: Open-i Indiana University Chest X-ray Collection
- Source: https://openi.nlm.nih.gov/imgs/collections/NLMCXR_reports.tgz
- License: CC BY-NC-ND 4.0
- Source archive SHA-256: `8fb6de7eec73d8c3665067ad4bb003ccd57f971ae316d2642e1627ac7268667a`
- Original XML, normalized report text, and row-level predictions were processed locally and are not committed.
- Only aggregate, non-identifying extraction counts are published here.

## Aggregate extraction results

- Reports processed: 3927
- Reports with an explicit recommendation candidate: 454 (11.561%)
- Reports flagged for review: 3813 (97.097%)
- Reports classified as negated: 12
- Candidate reports with a modality: 112
- Candidate reports with an interval: 10

### Candidate modality counts

| Modality | Count |
|---|---:|
| CT | 38 |
| CTA | 2 |
| MRI | 1 |
| Nuclear Medicine | 1 |
| Ultrasound | 62 |
| X-ray | 8 |

## Interpretation boundary

Unlabeled public-corpus extraction yield; not sensitivity, specificity, or clinical accuracy.
The corpus has no project-specific gold annotations, so these aggregates establish real-world wording exposure and extraction yield only. Synthetic fixtures remain the public regression oracle.
