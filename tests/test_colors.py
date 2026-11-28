# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import unittest

from colors import (
    COLORS,
    DEFAULT_COLOR,
    DISABLED_COLOR,
    normalize_color,
    color_name,
    color_hex,
    alarm_color,
)


class ColorTests(unittest.TestCase):

    def test_eight_colors(self):
        self.assertEqual(len(COLORS), 8)

    def test_valid_colors(self):
        for color in COLORS:
            with self.subTest(color=color):
                self.assertEqual(
                    normalize_color(color), color
                )

    def test_invalid_color(self):
        self.assertEqual(
            normalize_color("invalid"), DEFAULT_COLOR
        )

    def test_invalid_types(self):
        for value in (None, 42, [], {}):
            with self.subTest(value=value):
                self.assertEqual(
                    normalize_color(value), DEFAULT_COLOR
                )

    def test_color_name(self):
        self.assertEqual(color_name("red"), "Vermelho")

    def test_hexadecimal_colors(self):
        for color in COLORS:
            with self.subTest(color=color):
                self.assertRegex(
                    color_hex(color),
                    r"^#[0-9a-fA-F]{6}$"
                )

    def test_legacy_alarm(self):
        self.assertEqual(
            alarm_color({}), color_hex(DEFAULT_COLOR)
        )

    def test_disabled_alarm_color(self):
        self.assertEqual(
            alarm_color({
                "color": "red",
                "enabled": False
            }),
            DISABLED_COLOR
        )


if __name__ == "__main__":
    unittest.main()
