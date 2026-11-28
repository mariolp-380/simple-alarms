# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import os
from pathlib import Path

DEFAULTS = {
    "run_in_background": True,
    "show_tray": True,
    "autostart": False,
    "start_hidden": False,
    "calendar_mode": "month",
}


def settings_path():
    base = Path(
        os.environ.get(
            "XDG_CONFIG_HOME",
            str(Path.home() / ".config")
        )
    )

    directory = base / "simple-alarms"
    directory.mkdir(parents=True, exist_ok=True)

    return directory / "settings.json"


def load_settings():
    settings = DEFAULTS.copy()

    try:
        path = settings_path()

        if path.exists():
            data = json.loads(
                path.read_text(encoding="utf-8")
            )

            if isinstance(data, dict):
                for key in DEFAULTS:
                    value = data.get(key)

                    if key == "calendar_mode":
                        if value in (
                            "month", "week", "three", "day"
                        ):
                            settings[key] = value

                    elif isinstance(value, bool):
                        settings[key] = value

    except (OSError, ValueError) as error:
        print(f"Erro ao carregar preferências: {error}")

    return settings


def save_settings(settings):
    path = settings_path()
    temporary = path.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            settings,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    temporary.replace(path)
