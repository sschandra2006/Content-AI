"""
CLI Integration Tests for ContentAI using Typer CliRunner.
"""
from typer.testing import CliRunner
from cli import app

runner = CliRunner()


def test_cli_root_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Autonomous Multi-Account Social Media Manager" in result.output
    assert "account" in result.output
    assert "video" in result.output
    assert "review" in result.output


def test_cli_account_commands(tmp_dir, monkeypatch):
    # Route settings storage to isolated temp dir
    from config import settings
    monkeypatch.setattr(settings, "accounts_dir", tmp_dir / "accounts")

    # Add account
    add_res = runner.invoke(app, [
        "account", "add",
        "-p", "instagram",
        "-h", "@cli_creator",
        "-n", "CLI Creator Channel",
        "-l", "6"
    ])
    assert add_res.exit_code == 0
    assert "Successfully registered account" in add_res.output

    # List accounts
    list_res = runner.invoke(app, ["account", "list"])
    assert list_res.exit_code == 0
    assert "@cli_cre" in list_res.output

    # Check health
    check_res = runner.invoke(app, ["account", "check"])
    assert check_res.exit_code == 0
    assert "@cli_cre" in check_res.output


def test_cli_review_commands(sample_manifest_path: str):
    # List review
    list_res = runner.invoke(app, ["review", "list", "--manifest", sample_manifest_path])
    assert list_res.exit_code == 0
    assert "SAFE ZONE" in list_res.output
    assert "PENDING_RE" in list_res.output

    # Approve all
    approve_res = runner.invoke(app, ["review", "approve", "--all", "--manifest", sample_manifest_path])
    assert approve_res.exit_code == 0
    assert "Approved 2 reels" in approve_res.output

    # List review again to check updated status
    list_res_after = runner.invoke(app, ["review", "list", "--manifest", sample_manifest_path])
    assert list_res_after.exit_code == 0
    assert "APPROVED" in list_res_after.output


def test_cli_video_help():
    result = runner.invoke(app, ["video", "--help"])
    assert result.exit_code == 0
    assert "create" in result.output
    assert "batch" in result.output
