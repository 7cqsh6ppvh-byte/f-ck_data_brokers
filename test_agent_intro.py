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
