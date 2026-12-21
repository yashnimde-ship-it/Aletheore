import json

from typer.testing import CliRunner

from aletheore.cli import app

runner = CliRunner()


def _report(tmp_path):
    path = tmp_path / "report.sarif"
    path.write_text(json.dumps({"version": "2.1.0", "runs": []}))
    return path


def test_ingest_sarif_refuses_a_missing_path_and_creates_nothing(tmp_path):
    missing = tmp_path / "typo"
    result = runner.invoke(app, ["ingest-sarif", str(_report(tmp_path)), "--path", str(missing)])
    assert result.exit_code == 1
    assert "path does not exist" in result.output
    assert not missing.exists()


def test_query_dataflow_refuses_a_missing_path(tmp_path):
    result = runner.invoke(app, ["query-dataflow", "--path", str(tmp_path / "typo")])
    assert result.exit_code == 1
    assert "path does not exist" in result.output


def test_ingest_sarif_names_a_missing_report(tmp_path):
    report = tmp_path / "missing.sarif"
    result = runner.invoke(app, ["ingest-sarif", str(report), "--path", str(tmp_path)])
    assert result.exit_code == 1
    assert f"cannot read SARIF {report}: not found" in result.output
    assert "Traceback" not in result.output


def test_ingest_sarif_valid_run_is_unchanged(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    result = runner.invoke(app, ["ingest-sarif", str(_report(tmp_path)), "--path", str(repo)])
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["paths_imported"] == 0
    assert (repo / ".aletheore" / "dataflow.json").exists()
    result = runner.invoke(app, ["query-dataflow", "--path", str(repo)])
    assert result.exit_code == 0
    assert "0 source-to-sink path(s)" in result.output


def test_ingest_sarif_names_a_report_that_is_not_json(tmp_path):
    report = tmp_path / "bad.sarif"
    report.write_text("not json")
    result = runner.invoke(app, ["ingest-sarif", str(report), "--path", str(tmp_path)])
    assert result.exit_code == 1
    assert f"cannot read SARIF {report}: not valid JSON" in result.output
