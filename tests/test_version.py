from importlib.metadata import version

from rad_followup_auditor import __version__


def test_package_version_matches_distribution_metadata() -> None:
    assert __version__ == version("rad-followup-auditor")
