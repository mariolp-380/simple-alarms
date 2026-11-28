# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime as dt
import unittest

from scheduler import (
    alarm_date,
    alarm_datetime,
    next_alarm,
    due_alarms,
    alarms_for_date,
)


class SchedulerTests(unittest.TestCase):

    def setUp(self):
        self.now = dt.datetime(2026, 11, 28, 10, 0)
        self.alarm = {
            "id": "test",
            "name": "Teste",
            "hour": 12,
            "minute": 0,
            "enabled": True,
            "days": [],
        }

    def alarm_with(self, **changes):
        return dict(self.alarm, **changes)

    def test_date_valid(self):
        alarm = self.alarm_with(date="2026-12-01")
        self.assertEqual(
            alarm_date(alarm), dt.date(2026, 12, 1)
        )

    def test_date_invalid(self):
        alarm = self.alarm_with(date="invalid")
        self.assertIsNone(alarm_date(alarm))

    def test_date_missing(self):
        self.assertIsNone(alarm_date(self.alarm))

    def test_alarm_datetime(self):
        self.assertEqual(
            alarm_datetime(self.alarm, self.now.date()),
            dt.datetime(2026, 11, 28, 12, 0)
        )

    def test_next_alarm_today(self):
        self.assertEqual(
            next_alarm(self.alarm, self.now),
            dt.datetime(2026, 11, 28, 12, 0)
        )

    def test_next_alarm_tomorrow(self):
        alarm = self.alarm_with(hour=8)
        self.assertEqual(
            next_alarm(alarm, self.now),
            dt.datetime(2026, 11, 29, 8, 0)
        )

    def test_disabled_alarm(self):
        alarm = self.alarm_with(enabled=False)
        self.assertIsNone(next_alarm(alarm, self.now))

    def test_weekly_recurrence(self):
        alarm = self.alarm_with(days=[0])
        self.assertEqual(
            next_alarm(alarm, self.now),
            dt.datetime(2026, 11, 30, 12, 0)
        )

    def test_specific_future_date(self):
        alarm = self.alarm_with(date="2026-12-25")
        self.assertEqual(
            next_alarm(alarm, self.now),
            dt.datetime(2026, 12, 25, 12, 0)
        )

    def test_specific_past_date(self):
        alarm = self.alarm_with(date="2026-11-27")
        self.assertIsNone(next_alarm(alarm, self.now))

    def test_specific_invalid_date(self):
        alarm = self.alarm_with(date="invalid")
        self.assertIsNone(next_alarm(alarm, self.now))

    def test_due_alarm(self):
        end = dt.datetime(2026, 11, 28, 12, 0)
        self.assertEqual(
            due_alarms([self.alarm], self.now, end),
            [(self.alarm, end)]
        )

    def test_not_due_yet(self):
        end = dt.datetime(2026, 11, 28, 11, 59)
        self.assertEqual(
            due_alarms([self.alarm], self.now, end), []
        )

    def test_clock_moves_backwards(self):
        end = self.now - dt.timedelta(hours=1)
        self.assertEqual(
            due_alarms([self.alarm], self.now, end), []
        )

    def test_midnight_transition(self):
        alarm = self.alarm_with(hour=0)
        start = dt.datetime(2026, 11, 28, 23, 59)
        end = dt.datetime(2026, 11, 29, 0, 0)
        self.assertEqual(
            due_alarms([alarm], start, end),
            [(alarm, end)]
        )

    def test_calendar_occurrences(self):
        date = self.now.date()

        early = self.alarm_with(
            id="early", hour=8, days=[5]
        )

        dated = self.alarm_with(
            id="dated", hour=11,
            date=date.isoformat()
        )

        disabled = self.alarm_with(
            id="disabled", hour=7, enabled=False
        )

        self.assertEqual(
            alarms_for_date(
                [self.alarm, dated, disabled, early],
                date,
                self.now
            ),
            [early, dated, self.alarm]
        )


if __name__ == "__main__":
    unittest.main()
