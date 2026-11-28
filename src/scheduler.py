# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime


def next_alarm(alarm, now):
    if not alarm.get("enabled", True):
        return None

    days = alarm.get("days", [])

    for offset in range(8):
        date = now.date() + datetime.timedelta(
            days=offset
        )

        if days and date.weekday() not in days:
            continue

        trigger = datetime.datetime.combine(
            date,
            datetime.time(
                alarm["hour"],
                alarm["minute"]
            )
        )

        if trigger > now:
            return trigger

    return None


def due_alarms(alarms, since, now):
    if now < since:
        return []

    result = []

    for alarm in alarms:
        trigger = next_alarm(alarm, since)

        if trigger is not None and trigger <= now:
            result.append((alarm, trigger))

    return result
