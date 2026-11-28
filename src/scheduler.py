# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime


def alarm_date(alarm):
    value = alarm.get("date")

    if not value:
        return None

    try:
        return datetime.date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def alarm_datetime(alarm, date):
    return datetime.datetime.combine(
        date,
        datetime.time(
            alarm["hour"],
            alarm["minute"]
        )
    )


def next_alarm(alarm, now):
    if not alarm.get("enabled", True):
        return None

    days = alarm.get("days", [])
    date = alarm_date(alarm)

    # Alarme único com data específica.
    if not days and alarm.get("date"):
        if date is None:
            return None

        trigger = alarm_datetime(alarm, date)

        if trigger > now:
            return trigger

        return None

    # Alarmes tradicionais e recorrentes.
    for offset in range(8):
        date = now.date() + datetime.timedelta(
            days=offset
        )

        if days and date.weekday() not in days:
            continue

        trigger = alarm_datetime(alarm, date)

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


def alarms_for_date(alarms, date, now=None):
    if now is None:
        now = datetime.datetime.now()

    result = []

    for alarm in alarms:
        days = alarm.get("days", [])
        specific_date = alarm_date(alarm)

        if days:
            if date.weekday() in days:
                result.append(alarm)

        elif alarm.get("date"):
            if specific_date == date:
                result.append(alarm)

        elif alarm.get("enabled", True):
            trigger = next_alarm(alarm, now)

            if trigger and trigger.date() == date:
                result.append(alarm)

    return sorted(
        result,
        key=lambda a: (a["hour"], a["minute"])
    )
