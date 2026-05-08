from click.testing import CliRunner

from trismegistus.cli.main import cli


def test_cli_init_and_agent_flow():
    runner = CliRunner()
    with runner.isolated_filesystem():
        assert runner.invoke(cli, ["init"]).exit_code == 0
        created = runner.invoke(cli, ["agent", "create", "dev"])
        assert created.exit_code == 0
        listed = runner.invoke(cli, ["agent", "list"])
        assert "dev" in listed.output
        assert runner.invoke(cli, ["agent", "start", "dev"]).exit_code == 0
        assert "running" in runner.invoke(cli, ["agent", "status", "dev"]).output
        assert runner.invoke(cli, ["agent", "stop", "dev"]).exit_code == 0


def test_cli_status_radar_and_simple_commands():
    runner = CliRunner()
    with runner.isolated_filesystem():
        runner.invoke(cli, ["init"])
        assert runner.invoke(cli, ["status"]).exit_code == 0
        assert runner.invoke(cli, ["radar"]).exit_code == 0
        assert runner.invoke(cli, ["security"]).exit_code == 0
        assert runner.invoke(cli, ["budget"]).exit_code == 0
        assert runner.invoke(cli, ["chronicle"]).exit_code == 0
        assert runner.invoke(cli, ["predict"]).exit_code == 0
        assert runner.invoke(cli, ["evolve"]).exit_code == 0


def test_cli_domain_commands():
    runner = CliRunner()
    with runner.isolated_filesystem():
        assert runner.invoke(cli, ["deploy", "dev"]).exit_code == 0
        assert runner.invoke(cli, ["simulate", "examples/incident-response.yaml"]).exit_code == 0
        assert runner.invoke(cli, ["review", "42"]).exit_code == 0


def test_cli_demo_runs():
    runner = CliRunner()
    result = runner.invoke(cli, ["demo"])
    assert result.exit_code == 0
    assert "HERMES demo complete" in result.output
