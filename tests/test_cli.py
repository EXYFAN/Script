from __future__ import annotations

from pytest import CaptureFixture

from bazi.cli import main


def test_version_flag(capsys: CaptureFixture[str]) -> None:
    exit_code = main(["--version"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out.strip() == "0.1.0"
