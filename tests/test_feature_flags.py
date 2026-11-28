import os
import unittest
from pathlib import Path
from unittest.mock import patch

import feature_flags


class FeatureFlagTests(unittest.TestCase):
    def setUp(self):
        self.event_log = Path("data/.test-feature-events.jsonl")
        self.event_log.unlink(missing_ok=True)

    def tearDown(self):
        self.event_log.unlink(missing_ok=True)

    def test_flag_defaults_to_disabled(self):
        with patch.object(feature_flags, "EVENT_LOG", self.event_log):
            self.assertFalse(feature_flags.is_enabled("new-dashboard", "user-1"))

    def test_environment_override_enables_flag(self):
        with patch.object(feature_flags, "EVENT_LOG", self.event_log), patch.dict(
            os.environ, {"FEATURE_NEW_DASHBOARD": "true"}
        ):
            self.assertTrue(feature_flags.is_enabled("new-dashboard", "user-1"))

    def test_environment_override_can_disable_flag(self):
        with patch.object(feature_flags, "EVENT_LOG", self.event_log), patch.dict(
            os.environ, {"FEATURE_NEW_DASHBOARD": "false"}
        ):
            self.assertFalse(feature_flags.is_enabled("new-dashboard", "user-1"))

    def test_ab_assignment_is_deterministic(self):
        with patch.object(feature_flags, "EVENT_LOG", self.event_log):
            first = feature_flags.variant("dashboard-copy", "user-1")
            self.assertEqual(first, feature_flags.variant("dashboard-copy", "user-1"))
            self.assertIn(first, {"A", "B"})

    def test_events_are_written_as_json_lines(self):
        event_log = Path("data/.test-feature-events.jsonl")
        event_log.unlink(missing_ok=True)
        try:
            with patch.object(feature_flags, "EVENT_LOG", event_log):
                feature_flags.is_enabled("new-dashboard", "user-1")
                feature_flags.variant("dashboard-copy", "user-1")
                lines = event_log.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(lines), 2)
                self.assertIn('"event": "flag_evaluated"', lines[0])
        finally:
            event_log.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
