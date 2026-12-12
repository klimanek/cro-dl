"""The console entry point, exercised the way a user runs it."""

import os
import subprocess
import sys
import unittest
from unittest import mock

from crodl import __version__
from crodl.main import run


class TestTheEntryPointFunction(unittest.TestCase):
    def test_it_calls_the_command(self):
        with mock.patch("crodl.main.main") as command:
            run()

        command.assert_called_once_with()


class TestTheEntryPoint(unittest.TestCase):
    def test_it_answers_version(self):
        result = subprocess.run(
            [sys.executable, "-m", "crodl.run", "--version"],
            capture_output=True,
            text=True,
            timeout=30,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(__version__, result.stdout)

    def test_it_answers_help_with_its_options(self):
        """What a user is told to pass: a URL, or the word `server`."""
        result = subprocess.run(
            [sys.executable, "-m", "crodl.run", "--help"],
            capture_output=True,
            # The child writes cp1252 because of the env below, so read it that
            # way too; a UTF-8 read would fail on the first Czech letter.
            text=True,
            encoding="cp1252",
            timeout=30,
            # A Windows console encodes as cp1252 while the help text is Czech -
            # this is the condition under which `--help` used to raise.
            env={**os.environ, "PYTHONIOENCODING": "cp1252"},
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--no-accents", result.stdout)
        self.assertIn("--reload", result.stdout)


if __name__ == "__main__":
    unittest.main()
