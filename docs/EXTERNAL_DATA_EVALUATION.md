# External Data Evaluation

This repository may be evaluated with external public or institutionally governed data stored outside the Git checkout.

Set the external data root with an environment variable:

```bash
export EXTERNAL_DATA_ROOT=/path/to/RadiologyExternalValidation
```

On Windows PowerShell:

```powershell
$env:EXTERNAL_DATA_ROOT = "<external-data-root>"
```

Do not commit raw datasets, downloaded terminology files, credentials, model weights, large predictions, caches, or local machine paths. Public reports should use placeholders such as `${EXTERNAL_DATA_ROOT}` and should distinguish software tests, synthetic benchmarks, public-data evaluations, and clinical validation.

Current evidence status for this project is tracked in the external validation workspace, not in this repository.

## Open-i IU X-ray public corpus

The project has been evaluated against the public Indiana University Chest X-ray report collection hosted by the U.S. National Library of Medicine Open-i service.

- Report archive: <https://openi.nlm.nih.gov/imgs/collections/NLMCXR_reports.tgz>
- Collection browser and source context: <https://openi.nlm.nih.gov/gridquery?coll=cxr&it=xg&m=1&n=100>
- License: [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)
- Retrieved: 2026-07-17
- Archive SHA-256: `8fb6de7eec73d8c3665067ad4bb003ccd57f971ae316d2642e1627ac7268667a`

The archive, extracted XML, normalized CSV, and row-level predictions must remain under a gitignored external-data directory. Do not commit, publish, or redistribute original or modified report text. The checked-in evaluation contains only aggregate counts and does not claim sensitivity, specificity, or clinical accuracy because the public corpus has no project-specific gold annotations.

### Reproduce locally

```powershell
New-Item -ItemType Directory -Force external_data/openi | Out-Null
curl.exe -L --fail -o external_data/openi/NLMCXR_reports.tgz https://openi.nlm.nih.gov/imgs/collections/NLMCXR_reports.tgz
tar -xzf external_data/openi/NLMCXR_reports.tgz -C external_data/openi
python scripts/import_openi_reports.py external_data/openi/ecgen-radiology external_data/openi/openi_reports.csv
python scripts/evaluate_public_corpus.py external_data/openi/openi_reports.csv external_data/openi/NLMCXR_reports.tgz docs/validation/openi_public_corpus_metrics.json docs/validation/openi_public_corpus_report.md
```

The importer verifies the expected Open-i license on every record and rejects missing or duplicate report identifiers. The evaluator emits aggregate results only. Public regression fixtures remain synthetic.
