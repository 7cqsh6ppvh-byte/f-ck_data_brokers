import contextlib
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import fuck_data_brokers as app


class AgentIntroTests(unittest.TestCase):
    def test_logo_is_shown_only_on_first_interactive_launch(self):
        class Terminal(io.StringIO):
            encoding = "utf-8"

            def isatty(self):
                return True

        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, {"FDB_HOME": directory, "NO_COLOR": "1"}):
            output = Terminal()
            with patch.object(app.sys, "stdin", io.StringIO()), contextlib.redirect_stdout(output):
                app.show_first_run_agent()
            self.assertEqual(list(Path(directory).iterdir()), [])
            with patch.object(app.sys, "stdin", Terminal()), contextlib.redirect_stdout(output):
                app.show_first_run_agent()
                first = output.getvalue()
                self.assertIn("\u25cf", first)
                app.show_first_run_agent()
                self.assertEqual(output.getvalue(), first)

    def test_ctrl_c_during_the_animation_skips_it_and_gives_the_cursor_back(self):
        class Terminal(io.StringIO):
            encoding = "utf-8"

            def isatty(self):
                return True

        environment = {k: v for k, v in os.environ.items() if k not in ("NO_COLOR", "TERM")}
        with tempfile.TemporaryDirectory() as directory:
            environment.update(FDB_HOME=directory, WT_SESSION="test")
            output = Terminal()
            with patch.dict(os.environ, environment, clear=True), patch.object(app.sys, "stdin", Terminal()), \
                    patch.object(app.time, "sleep", side_effect=KeyboardInterrupt), patch.object(app, "read_prompt", side_effect=EOFError), \
                    contextlib.redirect_stdout(output):
                app.menu()
            intro, _, after = output.getvalue().partition("\033[?25h")
            self.assertIn("\033[?25l", intro, "the animation had started")
            self.assertIn("Get started (1/3)", after, "the menu still comes after Ctrl+C")
            self.assertTrue((Path(directory) / "intro-seen").exists(), "a skipped intro counts as seen")
