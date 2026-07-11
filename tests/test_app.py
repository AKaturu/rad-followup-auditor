from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = (
    Path(__file__).parents[1]
    / "src"
    / "rad_followup_auditor"
    / "app"
    / "main.py"
)


def test_dashboard_runs_synthetic_analysis(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(str(APP_PATH), default_timeout=20).run()

    assert not app.exception
    assert app.title[0].value == "rad-followup-auditor"
    assert [tab.label for tab in app.tabs] == [
        "Demo Data",
        "Upload Reports",
        "Generate Report",
    ]

    _element_with_label(app.number_input, "Number of reports").set_value(10)
    _element_with_label(app.button, "Generate and Analyze Demo").click().run(timeout=20)

    assert not app.exception
    assert any("Generated 10 reports" in item.value for item in app.success)
    metric_labels = {item.label for item in app.metric}
    assert {"Total Reports", "With Recommendations", "Review Required"} <= metric_labels
    assert (tmp_path / "outputs" / "demo" / "demo_reports.csv").exists()


def _element_with_label(elements, label: str):
    return next(element for element in elements if element.label == label)
