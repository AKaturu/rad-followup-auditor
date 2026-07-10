"""Load versioned, local-only extraction rule files."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import DEFAULT_CONFIG, ExtractionConfig

RULE_SCHEMA_VERSION = 1


@dataclass
class RulePayload:
    recommendation_patterns: list[str]
    exclude_patterns: list[str]
    modality_aliases: list[tuple[str, str]]
    finding_terms: list[str]


def load_extraction_config(
    custom_patterns: str | Path | None = None,
    exclude_patterns: str | Path | None = None,
    *,
    base: ExtractionConfig = DEFAULT_CONFIG,
) -> ExtractionConfig:
    """Combine optional rule files with the immutable extraction configuration.

    JSON files may contain recommendation/exclude regexes, modality aliases, and
    literal finding terms. Plain-text files remain supported for one regex per
    line, preserving the original CLI behavior.
    """

    recommendation_rules = list(base.custom_recommendation_patterns)
    exclude_rules = list(base.exclude_patterns)
    modality_aliases = list(base.custom_modality_aliases)
    finding_terms = list(base.custom_finding_terms)

    if custom_patterns:
        _extend_rule_lists(
            _load_rule_file(custom_patterns),
            recommendation_rules,
            exclude_rules,
            modality_aliases,
            finding_terms,
        )

    if exclude_patterns:
        _extend_rule_lists(
            _load_rule_file(exclude_patterns, default_kind="exclude"),
            recommendation_rules,
            exclude_rules,
            modality_aliases,
            finding_terms,
        )

    _validate_regexes(recommendation_rules, "recommendation_patterns")
    _validate_regexes(exclude_rules, "exclude_patterns")

    return ExtractionConfig(
        window_chars_before=base.window_chars_before,
        window_chars_after=base.window_chars_after,
        min_interval_value=base.min_interval_value,
        max_interval_value=base.max_interval_value,
        default_interval_unit=base.default_interval_unit,
        negation_radius_chars=base.negation_radius_chars,
        high_confidence_threshold=base.high_confidence_threshold,
        medium_confidence_threshold=base.medium_confidence_threshold,
        custom_recommendation_patterns=tuple(_unique(recommendation_rules)),
        exclude_patterns=tuple(_unique(exclude_rules)),
        custom_modality_aliases=tuple(_unique_pairs(modality_aliases)),
        custom_finding_terms=tuple(_unique(finding_terms)),
    )


def _extend_rule_lists(
    payload: RulePayload,
    recommendation_rules: list[str],
    exclude_rules: list[str],
    modality_aliases: list[tuple[str, str]],
    finding_terms: list[str],
) -> None:
    recommendation_rules.extend(payload.recommendation_patterns)
    exclude_rules.extend(payload.exclude_patterns)
    modality_aliases.extend(payload.modality_aliases)
    finding_terms.extend(payload.finding_terms)


def _load_rule_file(
    path: str | Path,
    *,
    default_kind: str = "recommendation",
) -> RulePayload:
    source = Path(path)
    text = source.read_text(encoding="utf-8")
    if source.suffix.lower() == ".json":
        payload = json.loads(text)
        if not isinstance(payload, dict):
            raise ValueError("Custom rule JSON must be an object")
        return _payload_from_json(payload)

    rules = [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    if default_kind == "exclude":
        return RulePayload([], rules, [], [])
    return RulePayload(rules, [], [], [])


def _payload_from_json(payload: dict[str, Any]) -> RulePayload:
    version = payload.get("schema_version")
    if version is not None and version != RULE_SCHEMA_VERSION:
        raise ValueError(
            f"Unsupported custom rule schema_version {version!r}; expected {RULE_SCHEMA_VERSION}"
        )

    recommendation_keys = (
        "recommendation_patterns",
        "custom_patterns",
        "include_patterns",
        "recommendation_triggers",
    )
    exclude_keys = ("exclude_patterns", "false_positive_patterns", "suppression_patterns")
    return RulePayload(
        recommendation_patterns=_collect_patterns(payload, recommendation_keys),
        exclude_patterns=_collect_patterns(payload, exclude_keys),
        modality_aliases=_collect_modality_aliases(payload),
        finding_terms=_collect_string_values(payload.get("finding_terms", []), "finding_terms"),
    )


def _collect_patterns(payload: dict[str, Any], keys: tuple[str, ...]) -> list[str]:
    patterns: list[str] = []
    for key in keys:
        patterns.extend(_collect_pattern_values(payload.get(key, []), key))
    return patterns


def _collect_pattern_values(values: Any, key: str) -> list[str]:
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        raise ValueError(f"Custom rule value for {key} must be a string or list")

    patterns: list[str] = []
    for item in values:
        if isinstance(item, str):
            patterns.append(item)
        elif isinstance(item, dict) and isinstance(item.get("pattern"), str):
            patterns.append(item["pattern"])
        else:
            raise ValueError(f"Invalid custom rule entry under {key}: {item!r}")
    return patterns


def _collect_modality_aliases(payload: dict[str, Any]) -> list[tuple[str, str]]:
    aliases = payload.get("modality_aliases", {})
    if isinstance(aliases, dict):
        return [_validate_alias_pair(alias, canonical) for alias, canonical in aliases.items()]
    if not isinstance(aliases, list):
        raise ValueError("modality_aliases must be an object or list")

    pairs: list[tuple[str, str]] = []
    for item in aliases:
        if not isinstance(item, dict):
            raise ValueError("Each modality_aliases entry must be an object")
        pairs.append(_validate_alias_pair(item.get("alias"), item.get("canonical")))
    return pairs


def _validate_alias_pair(alias: Any, canonical: Any) -> tuple[str, str]:
    if not isinstance(alias, str) or not alias.strip():
        raise ValueError("modality alias values must be non-empty strings")
    if not isinstance(canonical, str) or not canonical.strip():
        raise ValueError("modality alias canonical values must be non-empty strings")
    return alias.strip(), canonical.strip()


def _collect_string_values(values: Any, key: str) -> list[str]:
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise ValueError(f"{key} must be a string or list of strings")
    return [value.strip() for value in values if value.strip()]


def _validate_regexes(patterns: list[str], key: str) -> None:
    for pattern in patterns:
        try:
            re.compile(pattern)
        except re.error as exc:
            raise ValueError(f"Invalid regex in {key}: {pattern!r}: {exc}") from exc


def _unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def _unique_pairs(values: list[tuple[str, str]]) -> list[tuple[str, str]]:
    return list(dict.fromkeys((alias.lower(), canonical) for alias, canonical in values))
