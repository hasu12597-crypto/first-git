import os
import unittest
from pathlib import Path
from unittest.mock import patch

import feature_flags


class FeatureFlagTests(unittest.TestCase):
    def test_environment_override_and_ab_assignment(self):
        event_log = Path("data/.test-feature-events.jsonl")
        event_log.unlink(missing_ok=True)
        try:
            with patch.object(feature_flags, "EVENT_LOG", event_log), patch.dict(
                os.environ, {"FEATURE_NEW_DASHBOARD": "true"}
            ):
                self.assertTrue(feature_flags.is_enabled("new-dashboard", "user-1"))
                self.assertIn(feature_flags.variant("dashboard-copy", "user-1"), {"A", "B"})
                self.assertEqual(len(event_log.read_text(encoding="utf-8").splitlines()), 2)
        finally:
            event_log.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
