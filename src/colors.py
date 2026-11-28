# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

COLORS = {
    "blue": ("Azul", "#3584e4"),
    "green": ("Verde", "#26a269"),
    "yellow": ("Amarelo", "#e5a50a"),
    "orange": ("Laranja", "#e66100"),
    "red": ("Vermelho", "#e01b24"),
    "purple": ("Roxo", "#9141ac"),
    "teal": ("Turquesa", "#33bfb1"),
    "gray": ("Cinza", "#929292"),
}

DEFAULT_COLOR = "blue"
DISABLED_COLOR = "#929292"


def normalize_color(color):
    if isinstance(color, str) and color in COLORS:
        return color
    return DEFAULT_COLOR


def color_name(color):
    return COLORS[normalize_color(color)][0]


def color_hex(color):
    return COLORS[normalize_color(color)][1]


def alarm_color(alarm):
    if not alarm.get("enabled", True):
        return DISABLED_COLOR

    return color_hex(
        alarm.get("color", DEFAULT_COLOR)
    )
