# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import json
import os
from pathlib import Path


def data_directory():
    base = Path(
        os.environ.get(
            "XDG_DATA_HOME",
            str(Path.home() / ".local/share")
        )
    )

    directory = base / "simple-alarms"
    directory.mkdir(parents=True, exist_ok=True)

    return directory


def load_alarms():
    path = data_directory() / "alarms.json"

    if not path.exists():
        return []

    with path.open(encoding="utf-8") as file:
        alarms = json.load(file)

    if not isinstance(alarms, list):
        raise ValueError("Arquivo de alarmes inválido")

    return alarms


def save_alarms(alarms):
    path = data_directory() / "alarms.json"
    temporary = path.with_suffix(".tmp")

    with temporary.open("w", encoding="utf-8") as file:
        json.dump(
            alarms,
            file,
            ensure_ascii=False,
            indent=2
        )

    temporary.replace(path)
