# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import calendar
import datetime

from gi.repository import Gtk, Adw

from colors import alarm_color
from scheduler import alarms_for_date


MONTHS = (
    "Janeiro", "Fevereiro", "Março",
    "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro",
    "Outubro", "Novembro", "Dezembro"
)

WEEKDAYS = (
    "Segunda-feira", "Terça-feira",
    "Quarta-feira", "Quinta-feira",
    "Sexta-feira", "Sábado", "Domingo"
)

SHORT_DAYS = (
    "Seg", "Ter", "Qua", "Qui",
    "Sex", "Sáb", "Dom"
)


class CalendarView(Gtk.Box):

    def __init__(self, get_alarms,
                 on_edit, on_add,
                 initial_mode="month",
                 on_mode_changed=None):

        super().__init__(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=8
        )

        self.get_alarms = get_alarms
        self.on_edit = on_edit
        self.on_add = on_add
        self.mode = (
            initial_mode
            if initial_mode in (
                "month", "week", "three", "day"
            )
            else "month"
        )

        self.on_mode_changed = on_mode_changed

        self.selected_date = datetime.date.today()

        self.set_margin_top(12)
        self.set_margin_bottom(12)
        self.set_margin_start(12)
        self.set_margin_end(12)

        # Navegação.
        navigation = Gtk.Box(spacing=6)

        previous = Gtk.Button.new_from_icon_name(
            "go-previous-symbolic"
        )
        previous.add_css_class("flat")
        previous.connect(
            "clicked", self.move_month, -1
        )

        following = Gtk.Button.new_from_icon_name(
            "go-next-symbolic"
        )
        following.add_css_class("flat")
        following.connect(
            "clicked", self.move_month, 1
        )

        self.month_label = Gtk.Label()
        self.month_label.set_hexpand(True)
        self.month_label.add_css_class("heading")

        today = Gtk.Button(label="Hoje")
        today.connect("clicked", self.go_today)

        navigation.append(previous)
        navigation.append(self.month_label)
        navigation.append(following)
        navigation.append(today)

        self.append(navigation)

        # Modos de visualização.
        modes = Gtk.Box()
        modes.add_css_class("linked")
        modes.set_homogeneous(True)

        previous_mode = None

        for key, label in (
            ("month", "1 mês"),
            ("week", "1 semana"),
            ("three", "3 dias"),
            ("day", "1 dia")
        ):
            button = Gtk.ToggleButton(label=label)

            if previous_mode is not None:
                button.set_group(previous_mode)

            previous_mode = button
            button.set_active(key == self.mode)

            button.connect(
                "toggled", self.change_mode, key
            )

            modes.append(button)

        self.append(modes)

        # Grade mensal.
        self.grid = Gtk.Grid(
            column_spacing=3,
            row_spacing=1,
            column_homogeneous=True
        )

        self.append(self.grid)
        self.append(Gtk.Separator())

        # Cabeçalho da agenda.
        agenda_header = Gtk.Box(spacing=6)

        self.agenda_title = Gtk.Label()
        self.agenda_title.set_hexpand(True)
        self.agenda_title.set_xalign(0)
        self.agenda_title.set_wrap(True)
        self.agenda_title.add_css_class("heading")

        agenda_header.append(self.agenda_title)

        self.append(agenda_header)

        # Lista de alarmes.
        self.agenda = Gtk.ListBox()
        self.agenda.set_selection_mode(
            Gtk.SelectionMode.NONE
        )
        self.agenda.add_css_class("boxed-list")

        agenda_scroll = Gtk.ScrolledWindow()

        agenda_scroll.set_policy(
            Gtk.PolicyType.NEVER,
            Gtk.PolicyType.AUTOMATIC
        )

        agenda_scroll.set_vexpand(True)
        agenda_scroll.set_min_content_height(100)
        agenda_scroll.set_child(self.agenda)

        self.append(agenda_scroll)

        self.refresh()

    def clear(self, widget):
        child = widget.get_first_child()

        while child is not None:
            following = child.get_next_sibling()
            widget.remove(child)
            child = following

    def change_mode(self, button, mode):
        if button.get_active():
            self.mode = mode

            if self.on_mode_changed is not None:
                self.on_mode_changed(mode)

            self.refresh()

    def move_month(self, button, offset):
        if self.mode != "month":
            step = {
                "week": 7,
                "three": 3,
                "day": 1
            }[self.mode]

            self.selected_date += datetime.timedelta(
                days=step * offset
            )

            self.refresh()
            return

        current = self.selected_date

        index = (
            current.year * 12
            + current.month - 1
            + offset
        )

        year, month = divmod(index, 12)
        month += 1

        last_day = calendar.monthrange(
            year, month
        )[1]

        self.selected_date = datetime.date(
            year, month,
            min(current.day, last_day)
        )

        self.refresh()

    def go_today(self, *_args):
        self.selected_date = datetime.date.today()
        self.refresh()

    def select_date(self, button, date):
        self.selected_date = date
        self.refresh()

    def add_selected(self, *_args):
        self.on_add(self.selected_date)

    def edit_alarm(self, button, alarm):
        self.on_edit(alarm)

    def refresh(self):
        self.clear(self.grid)
        self.clear(self.agenda)

        selected = self.selected_date
        today = datetime.date.today()
        now = datetime.datetime.now()
        alarms = self.get_alarms()

        if self.mode == "month":
            self.month_label.set_text(
                f"{MONTHS[selected.month - 1]} "
                f"de {selected.year}"
            )

            weeks = calendar.Calendar(
                firstweekday=0
            ).monthdatescalendar(
                selected.year, selected.month
            )

            headings = SHORT_DAYS

        else:
            if self.mode == "week":
                first = selected - datetime.timedelta(
                    days=selected.weekday()
                )
                count = 7

            elif self.mode == "three":
                first = selected - datetime.timedelta(
                    days=1
                )
                count = 3

            else:
                first = selected
                count = 1

            dates = [
                first + datetime.timedelta(days=i)
                for i in range(count)
            ]

            weeks = [dates]

            headings = [
                SHORT_DAYS[d.weekday()]
                for d in dates
            ]

            if count == 1:
                heading = selected.strftime("%d/%m/%Y")
            else:
                heading = (
                    f"{dates[0]:%d/%m} – "
                    f"{dates[-1]:%d/%m/%Y}"
                )

            self.month_label.set_text(heading)

        for column, name in enumerate(headings):
            label = Gtk.Label(label=name)
            label.add_css_class("dim-label")
            label.add_css_class("caption")

            self.grid.attach(
                label, column, 0, 1, 1
            )

        for row, week in enumerate(weeks, start=1):
            for column, date in enumerate(week):

                button = Gtk.Button()
                button.add_css_class("flat")

                if date == selected:
                    button.remove_css_class("flat")
                    button.add_css_class(
                        "suggested-action"
                    )

                content = Gtk.Box(
                    orientation=Gtk.Orientation.VERTICAL,
                    spacing=2
                )

                number = Gtk.Label(
                    label=str(date.day)
                )

                if date.month != selected.month:
                    number.add_css_class("dim-label")

                if date == today:
                    number.add_css_class("heading")

                content.append(number)

                dots = Gtk.Box(
                    spacing=2,
                    halign=Gtk.Align.CENTER
                )

                occurrences = alarms_for_date(
                    alarms, date, now
                )

                for alarm in occurrences[:3]:
                    dot = Gtk.Label()
                    color = alarm_color(alarm)

                    dot.set_markup(
                        f'<span foreground="{color}" '
                        f'size="small">●</span>'
                    )

                    dots.append(dot)

                if len(occurrences) > 3:
                    extra = Gtk.Label(label="+")
                    extra.add_css_class("caption")
                    dots.append(extra)

                dots.set_size_request(-1, 12)
                content.append(dots)

                button.set_child(content)
                button.set_tooltip_text(
                    f"{date.strftime('%d/%m/%Y')} — "
                    f"{len(occurrences)} alarme(s)"
                )

                button.connect(
                    "clicked", self.select_date, date
                )

                self.grid.attach(
                    button, column, row, 1, 1
                )

        self.refresh_agenda(alarms, now)

    def refresh_agenda(self, alarms, now):
        selected = self.selected_date

        if self.mode == "week":
            first = selected - datetime.timedelta(
                days=selected.weekday()
            )
            dates = [
                first + datetime.timedelta(days=i)
                for i in range(7)
            ]
            heading = "Alarmes da semana"

        elif self.mode == "three":
            dates = [
                selected + datetime.timedelta(days=i)
                for i in (-1, 0, 1)
            ]
            heading = "Alarmes dos três dias"

        else:
            dates = [selected]
            heading = (
                f"{WEEKDAYS[selected.weekday()]}, "
                f"{selected.day} de "
                f"{MONTHS[selected.month - 1].lower()}"
            )

        self.agenda_title.set_text(heading)

        grouped = len(dates) > 1
        total = 0

        for date in dates:
            occurrences = alarms_for_date(
                alarms, date, now
            )

            if not occurrences:
                continue

            total += len(occurrences)

            if grouped:
                day_header = Gtk.ListBoxRow()
                day_header.set_activatable(False)
                day_header.set_selectable(False)

                label = Gtk.Label(
                    label=(
                        f"{WEEKDAYS[date.weekday()]}, "
                        f"{date.day} de "
                        f"{MONTHS[date.month - 1].lower()}"
                    )
                )

                label.set_xalign(0)
                label.set_margin_start(12)
                label.set_margin_end(12)
                label.set_margin_top(10)
                label.set_margin_bottom(10)
                label.add_css_class("heading")

                day_header.set_child(label)
                self.agenda.append(day_header)

            for alarm in occurrences:
                self.append_alarm_row(alarm)

        if total == 0:
            row = Adw.ActionRow(
                title="Nenhum alarme",
                subtitle="Não há alarmes neste período."
            )
            row.set_activatable(False)
            self.agenda.append(row)

    def append_alarm_row(self, alarm):
        time_text = (
            f'{alarm["hour"]:02d}:'
            f'{alarm["minute"]:02d}'
        )

        row = Adw.ActionRow(
            title=time_text,
            subtitle=alarm.get("name", "Alarme")
        )

        row.set_use_markup(False)

        dot = Gtk.Label()
        color = alarm_color(alarm)

        dot.set_markup(
            f'<span foreground="{color}" '
            f'size="large">●</span>'
        )

        row.add_prefix(dot)

        edit = Gtk.Button.new_from_icon_name(
            "document-edit-symbolic"
        )
        edit.add_css_class("flat")
        edit.set_valign(Gtk.Align.CENTER)

        edit.connect(
            "clicked", self.edit_alarm, alarm
        )

        row.add_suffix(edit)

        if not alarm.get("enabled", True):
            row.add_css_class("dim-label")

        self.agenda.append(row)
