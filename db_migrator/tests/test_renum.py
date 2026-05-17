from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest

import db_migrator.renum as renum


def test_parse_prefix():
    assert renum.parse_prefix("00123_test.sql") == (123, 5)
    assert renum.parse_prefix("abc.sql") is None


def test_zero_pad():
    assert renum.zero_pad(7, 4) == "0007"


def test_rename_file_dry_run():
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp_dir:
        temp_path = Path(temp_dir)
        src = temp_path / "001_test.sql"
        dst = temp_path / "002_test.sql"
        src.write_text("x", encoding="utf-8")

        renum.rename_file(src, dst, dry_run=True)

        assert src.exists()
        assert not dst.exists()


def test_rename_file_real():
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp_dir:
        temp_path = Path(temp_dir)
        src = temp_path / "001_test.sql"
        dst = temp_path / "002_test.sql"
        src.write_text("x", encoding="utf-8")

        renum.rename_file(src, dst, dry_run=False)

        assert not src.exists()
        assert dst.exists()


def test_main_dry_run(monkeypatch, capsys):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp_dir:
        base = Path(temp_dir)
        migrations = base / "migrations"
        migrations.mkdir()
        (migrations / "001_a.sql").write_text("x", encoding="utf-8")
        (migrations / "002_b.sql").write_text("x", encoding="utf-8")

        monkeypatch.setattr(renum, "SCRIPT_DIR", base)
        monkeypatch.setattr(sys, "argv", ["renum.py", "migrations", "001", "up", "--dry-run"])

        with pytest.raises(SystemExit) as exc:
            renum.main()

        assert exc.value.code == 0
        captured = capsys.readouterr()
        assert "Dry-run" in captured.out or "dry-run" in captured.out


def test_main_invalid_prefix(monkeypatch, capsys):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp_dir:
        base = Path(temp_dir)
        migrations = base / "migrations"
        migrations.mkdir()

        monkeypatch.setattr(renum, "SCRIPT_DIR", base)
        monkeypatch.setattr(sys, "argv", ["renum.py", "migrations", "abc", "up"])

        with pytest.raises(SystemExit) as exc:
            renum.main()

        assert exc.value.code == 1
        assert "Некорректный from_prefix" in capsys.readouterr().out
