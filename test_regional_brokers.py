import contextlib
import io
import unittest
from unittest.mock import patch

import fuck_data_brokers as app


class RegionTests(unittest.TestCase):
    def test_regional_results_show_evidence_matched_brokers_only(self):
        state = {"brokers": {
            "more-eu": {"name": "Example Europe", "only": ["eu"]},
            "ca-example": {"name": "Example unspecified"},
            "app-demo": {"name": "Example platform", "only": ["eu"]},
            "dup": {"name": "Duplicate", "only": ["eu"], "same_as": "more-eu"},
        }}
        for choice, expected in (("3", "Example Europe"), ("7", "Example unspecified")):
            output = io.StringIO()
            with patch.object(app, "ask", side_effect=["9", choice]), patch.object(app, "load_brokers"), contextlib.redirect_stdout(output):
                app.browse_brokers(state)
            self.assertIn("1. " + expected, output.getvalue())
            self.assertNotIn("2. Example", output.getvalue())
            self.assertNotIn("Example platform", output.getvalue())
            self.assertNotIn("Duplicate", output.getvalue())

    def test_back_does_not_import(self):
        with patch.object(app, "ask", return_value="0"), patch.object(app, "load_brokers") as load, contextlib.redirect_stdout(io.StringIO()):
            app.browse_brokers({})
        load.assert_not_called()
