# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path

apps = {
    "Simple Alarms": "io.github.simplealarms.SimpleAlarms",
    "Clockenstein": "org.x.clockenstein.Clocks.Experimental"
}

for name, app in apps.items():
    totals = {"Rss": 0, "Pss": 0,
              "Private_Clean": 0, "Private_Dirty": 0}
    count = 0

    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue

        try:
            info = (p / "root/.flatpak-info").read_text()

            if f"name={app}\n" not in info:
                continue

            values = {}

            for line in (p / "smaps_rollup").read_text().splitlines():
                key, _, value = line.partition(":")
                if key in totals:
                    values[key] = int(value.split()[0])

            for key, value in values.items():
                totals[key] += value

            count += 1

        except (OSError, ValueError):
            continue

    print(f"\n=== {name} ===")

    if not count:
        print("Aplicativo fechado ou inacessível.")
        continue

    private = totals["Private_Clean"] + totals["Private_Dirty"]

    print(f"Processos:   {count}")
    print(f"RSS:         {totals['Rss']/1024:.2f} MiB")
    print(f"PSS:         {totals['Pss']/1024:.2f} MiB")
    print(f"RAM privada: {private/1024:.2f} MiB")
