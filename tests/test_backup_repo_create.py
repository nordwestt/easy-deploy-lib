"""easydeploy_backup_repo_create must use the action this borgmatic provides."""

from __future__ import annotations

import os
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path


class BackupRepoCreateTest(unittest.TestCase):
    repo_root = Path(__file__).resolve().parent.parent

    def _write_executable(self, path: Path, body: str) -> None:
        path.write_text(textwrap.dedent(body).lstrip())
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    def _borgmatic(self, help_text: str) -> str:
        return textwrap.dedent(
            f"""\
            #!/bin/bash
            printf '%s\\n' "$*" >> "$EVENTS"
            if [[ "$1" == "--help" ]]; then
                printf '%s\\n' {help_text!r}
            fi
            exit 0
            """
        )

    def _run(self, help_text: str, encryption: str | None = None) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            events = root / "events.log"
            fake_bin = root / "bin"
            fake_bin.mkdir()
            self._write_executable(fake_bin / "borgmatic", self._borgmatic(help_text))
            env = os.environ.copy()
            env["PATH"] = f"{fake_bin}:{env.get('PATH', '')}"
            env["EVENTS"] = str(events)
            env["BACKUP_REPO_TYPE"] = "sftp"
            if encryption is not None:
                env["BACKUP_REPO_ENCRYPTION"] = encryption
            result = subprocess.run(
                [
                    "/bin/bash",
                    "-c",
                    "source lib/init.sh && easydeploy_backup_repo_create /tmp/borgmatic.yaml",
                ],
                cwd=self.repo_root,
                env=env,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            return events.read_text().splitlines()

    def test_ubuntu_2404_borgmatic_uses_rcreate(self):
        lines = self._run("actions:\n    rcreate (init, -I)  Create a new, empty Borg repository\n")
        self.assertIn("--help", lines)
        self.assertTrue(any(line.startswith("--config ") and " rcreate " in f" {line} " for line in lines))
        self.assertTrue(any("--encryption repokey-blake2" in line for line in lines))
        self.assertFalse(any("repo-create" in line for line in lines))

    def test_borgmatic_19_uses_repo_create(self):
        lines = self._run("    repo-create (rcreate, init, -I)  Create a new, empty Borg repository\n")
        self.assertTrue(any(" repo-create " in f" {line} " for line in lines))
        self.assertFalse(any(" rcreate " in f" {line} " and "repo-create" not in line for line in lines))

    def test_old_borgmatic_falls_back_to_init(self):
        lines = self._run("    init (-I)  Create a new, empty Borg repository\n")
        self.assertTrue(any(" init " in f" {line} " for line in lines))

    def test_none_encryption_is_passed_through(self):
        lines = self._run("    rcreate (init, -I)\n", encryption="none")
        self.assertTrue(any("--encryption none" in line for line in lines))
