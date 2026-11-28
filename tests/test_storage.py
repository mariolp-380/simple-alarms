# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import os
import tempfile
import unittest
from unittest.mock import patch

from storage import (
    data_directory,
    load_alarms,
    save_alarms,
)


class StorageTests(unittest.TestCase):

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)

        environment = patch.dict(
            os.environ,
            {"XDG_DATA_HOME": temporary.name}
        )
        environment.start()
        self.addCleanup(environment.stop)

        self.alarm = {
            "id": "test",
            "name": "Reunião",
            "hour": 8,
            "minute": 30,
            "enabled": True,
            "days": [],
            "color": "green",
            "date": "2026-12-01",
        }

    def test_empty_storage(self):
        self.assertEqual(load_alarms(), [])

    def test_save_and_load(self):
        save_alarms([self.alarm])
        self.assertEqual(load_alarms(), [self.alarm])

    def test_unicode_preservation(self):
        save_alarms([self.alarm])
        self.assertEqual(
            load_alarms()[0]["name"], "Reunião"
        )

    def test_overwrite(self):
        save_alarms([self.alarm])
        save_alarms([])
        self.assertEqual(load_alarms(), [])

    def test_temporary_file_removed(self):
        save_alarms([self.alarm])
        self.assertFalse(
            (data_directory() / "alarms.tmp").exists()
        )

    def test_invalid_structure(self):
        path = data_directory() / "alarms.json"
        path.write_text("{}", encoding="utf-8")

        with self.assertRaises(ValueError):
            load_alarms()

    def test_corrupted_json(self):
        path = data_directory() / "alarms.json"
        path.write_text("{invalid", encoding="utf-8")

        with self.assertRaises(json.JSONDecodeError):
            load_alarms()

    def test_legacy_alarm(self):
        alarm = self.alarm.copy()
        alarm.pop("color")
        alarm.pop("date")

        save_alarms([alarm])
        self.assertEqual(load_alarms(), [alarm])


if __name__ == "__main__":
    unittest.main()
