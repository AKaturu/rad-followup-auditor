# Custom Rule Files

Use a local JSON rule file to add site-specific recommendation triggers, false-positive suppressions, modality aliases, and finding terms without modifying package code.

```json
{
  "schema_version": 1,
  "recommendation_patterns": [
    { "pattern": "next low-dose CT is due" },
    "return for diagnostic mammography"
  ],
  "exclude_patterns": [
    "follow-up at the discretion of the transplant team"
  ],
  "modality_aliases": {
    "LDCT": "CT",
    "diagnostic mammo": "Mammography"
  },
  "finding_terms": ["colloid cyst", "ground-glass opacity"]
}
```

Run extraction with the rule file:

```bash
rad-followup-auditor extract --csv reports.csv --output outputs/extract \
  --custom-patterns local_rules.json --json
```

The full contract is in [custom-rules.schema.json](schemas/custom-rules.schema.json). JSON is intentionally the only structured format so that local deployments do not need a YAML parser. Existing plain-text rule files remain supported with one regular expression per non-comment line.

`exclude_patterns` suppress only a matching clinical-management candidate. A separate imaging recommendation elsewhere in the same report is still extracted. Review all local patterns against an approved, de-identified validation set before operational use.

Do not put report text, patient identifiers, accession numbers, or credentials in a rule file. Keep local rule files outside the Git checkout unless they are synthetic, public, and approved for redistribution.
