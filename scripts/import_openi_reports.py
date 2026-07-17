"""Convert the local Open-i IU X-ray XML collection to a private CSV.

The output contains report text and must remain outside Git. The source archive is
available from NLM at https://openi.nlm.nih.gov/imgs/collections/NLMCXR_reports.tgz.
"""

from __future__ import annotations

import argparse
import csv
import xml.etree.ElementTree as ET
from collections.abc import Iterable
from pathlib import Path

EXPECTED_LICENSE = "http://creativecommons.org/licenses/by-nc-nd/4.0/"
SECTION_ORDER = ("COMPARISON", "INDICATION", "FINDINGS", "IMPRESSION")


def parse_report(path: Path) -> dict[str, str] | None:
    """Parse one Open-i report, rejecting records with unexpected licensing."""
    root = ET.parse(path).getroot()
    uid = root.find("uId")
    report_id = "" if uid is None else (uid.attrib.get("id") or uid.text or "").strip()
    license_type = root.findtext("licenseType", default="").strip()
    license_url = root.findtext("licenseURL", default="").strip()
    if not report_id:
        raise ValueError(f"Open-i record has no uId: {path}")
    if license_type != "open-access" or license_url != EXPECTED_LICENSE:
        raise ValueError(
            f"Unexpected Open-i license for {report_id}: {license_type!r}, {license_url!r}"
        )

    sections: dict[str, str] = {}
    for node in root.findall(".//AbstractText"):
        label = node.attrib.get("Label", "").strip().upper()
        text = " ".join("".join(node.itertext()).split())
        if label in SECTION_ORDER and text:
            sections[label] = text
    if not sections:
        return None

    report_text = "\n".join(
        f"{label}: {sections[label]}" for label in SECTION_ORDER if label in sections
    )
    return {
        "report_id": report_id,
        "report_text": report_text,
        "source_collection": "Open-i Indiana University Chest X-ray Collection",
        "source_license": "CC BY-NC-ND 4.0",
    }


def iter_reports(xml_dir: Path) -> Iterable[dict[str, str]]:
    paths = sorted(xml_dir.glob("*.xml"), key=lambda path: path.name.casefold())
    if not paths:
        raise ValueError(f"No XML reports found in {xml_dir}")
    seen: set[str] = set()
    for path in paths:
        report = parse_report(path)
        if report is None:
            continue
        report_id = report["report_id"]
        if report_id in seen:
            raise ValueError(f"Duplicate Open-i report id: {report_id}")
        seen.add(report_id)
        yield report


def write_csv(xml_dir: Path, output_path: Path) -> int:
    reports = list(iter_reports(xml_dir))
    if not reports:
        raise ValueError(f"No report text found in {xml_dir}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(reports[0]))
        writer.writeheader()
        writer.writerows(reports)
    return len(reports)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xml_dir", type=Path)
    parser.add_argument("output_csv", type=Path)
    args = parser.parse_args()
    count = write_csv(args.xml_dir, args.output_csv)
    print(f"Imported {count} Open-i reports to private local storage: {args.output_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
