# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import os
import tempfile
import unittest
from unittest.mock import patch

from settings import (
    DEFAULTS,
    settings_path,
    load_settings,
    save_settings,
)


class SettingsTests(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)

        environment = patch.dict(
            os.environ,
            {"XDG_CONFIG_HOME": temporary.name}
        )
        environment.start()
        self.addCleanup(environment.stop)

    def test_default_settings(self):
        self.assertEqual(load_settings(), DEFAULTS)

    def test_default_calendar_mode(self):
        self.assertEqual(
            load_settings()["calendar_mode"], "month"
        )

    def test_all_calendar_modes(self):
        for mode in ("month", "week", "three", "day"):
            with self.subTest(mode=mode):
                settings = DEFAULTS.copy()
                settings["calendar_mode"] = mode
                save_settings(settings)

                self.assertEqual(
                    load_settings()["calendar_mode"],
                    mode
                )

    def test_boolean_preferences(self):
        settings = DEFAULTS.copy()
        settings["run_in_background"] = False
        settings["show_tray"] = False
        settings["autostart"] = True
        settings["start_hidden"] = True

        save_settings(settings)
        self.assertEqual(load_settings(), settings)

    def test_invalid_calendar_mode(self):
        save_settings({"calendar_mode": "invalid"})
        self.assertEqual(
            load_settings()["calendar_mode"], "month"
        )

    def test_invalid_boolean(self):
        save_settings({"show_tray": "false"})
        self.assertEqual(
            load_settings()["show_tray"],
            DEFAULTS["show_tray"]
        )

    def test_corrupted_settings(self):
        settings_path().write_text(
            "{invalid", encoding="utf-8"
        )
        self.assertEqual(load_settings(), DEFAULTS)

    def test_legacy_settings(self):
        save_settings({"show_tray": False})

        loaded = load_settings()

        self.assertFalse(loaded["show_tray"])
        self.assertEqual(
            loaded["calendar_mode"], "month"
        )


if __name__ == "__main__":
    unittest.main()
