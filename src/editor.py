# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime
import uuid
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw, GLib
from colors import COLORS, normalize_color


class AlarmEditor(Adw.Dialog):

    def __init__(self, alarm, on_save, on_delete,
                 selected_date=None):
        super().__init__()

        self.alarm = alarm
        self.on_save = on_save
        self.on_delete = on_delete

        self.set_title(
            "Editar alarme" if alarm else "Novo alarme"
        )
        self.set_content_width(400)
        self.set_content_height(580)

        now = datetime.datetime.now()
        values = alarm or {}

        toolbar = Adw.ToolbarView()
        self.set_child(toolbar)

        header = Adw.HeaderBar()
        toolbar.add_top_bar(header)

        save = Gtk.Button(label="Salvar")
        save.add_css_class("suggested-action")
        save.connect("clicked", self.save)
        header.pack_end(save)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(
            Gtk.PolicyType.NEVER,
            Gtk.PolicyType.AUTOMATIC
        )
        toolbar.set_content(scroll)

        content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=20
        )

        content.set_margin_top(20)
        content.set_margin_bottom(20)
        content.set_margin_start(20)
        content.set_margin_end(20)

        scroll.set_child(content)

        time_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=8
        )
        time_box.set_halign(Gtk.Align.CENTER)

        self.hour = Gtk.SpinButton.new_with_range(
            0, 23, 1
        )
        self.hour.set_value(
            values.get("hour", now.hour)
        )
        self.hour.set_wrap(True)
        self.hour.set_numeric(True)
        self.hour.add_css_class("title-1")

        self.minute = Gtk.SpinButton.new_with_range(
            0, 59, 1
        )
        self.minute.set_value(
            values.get("minute", now.minute)
        )
        self.minute.set_wrap(True)
        self.minute.set_numeric(True)
        self.minute.add_css_class("title-1")

        colon = Gtk.Label(label=":")
        colon.add_css_class("title-1")

        time_box.append(self.hour)
        time_box.append(colon)
        time_box.append(self.minute)

        content.append(time_box)

        general = Adw.PreferencesGroup()

        self.name = Adw.EntryRow(
            title="Nome do alarme"
        )
        self.name.set_text(
            values.get("name", "Alarme")
        )
        general.add(self.name)

        self.sound_ids = [
            "classic", "rooster", "lion", "silent"
        ]

        self.preview_audio = None

        self.sound = Adw.ComboRow(
            title="Som do alarme"
        )

        self.sound.set_model(
            Gtk.StringList.new([
                "Alarme clássico",
                "Galo ao amanhecer",
                "Rugido de leão",
                "Silencioso"
            ])
        )

        selected = values.get("sound_id", "classic")

        if not values.get("sound", True):
            selected = "silent"

        if selected not in self.sound_ids:
            selected = "classic"

        self.sound.set_selected(
            self.sound_ids.index(selected)
        )

        general.add(self.sound)

        preview_row = Adw.ActionRow(title="Ouvir som")

        self.preview_button = Gtk.Button.new_from_icon_name(
            "media-playback-start-symbolic"
        )

        self.preview_button.set_valign(Gtk.Align.CENTER)
        self.preview_button.add_css_class("flat")
        self.preview_button.connect(
            "clicked", self.preview_sound
        )

        preview_row.add_suffix(self.preview_button)
        general.add(preview_row)

        self.sound.connect(
            "notify::selected", self.sound_changed
        )

        self.connect("closed", self.stop_preview)
        self.sound_changed()

        content.append(general)

        # Seletor visual de cores.
        self.selected_color = normalize_color(
            values.get("color")
        )

        color_group = Adw.PreferencesGroup(
            title="Cor do alarme"
        )

        color_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=6
        )
        color_box.set_homogeneous(True)

        self.color_buttons = {}
        previous = None

        for key, (name, hexadecimal) in COLORS.items():
            button = Gtk.ToggleButton()
            button.add_css_class("circular")
            button.set_tooltip_text(name)

            if previous is not None:
                button.set_group(previous)

            previous = button

            dot = Gtk.Label()
            dot.set_markup(
                f'<span foreground="{hexadecimal}" '
                f'size="xx-large">●</span>'
            )

            button.set_child(dot)
            button.set_active(
                key == self.selected_color
            )

            button.connect(
                "toggled", self.on_color_changed, key
            )

            self.color_buttons[key] = button
            color_box.append(button)

        color_group.add(color_box)

        self.color_label = Gtk.Label(
            label=COLORS[self.selected_color][0]
        )
        self.color_label.add_css_class("dim-label")
        color_group.add(self.color_label)

        content.append(color_group)

        # Agendamento compacto.
        date_group = Adw.PreferencesGroup(
            title="Agendamento"
        )

        self.schedule_mode = Adw.ComboRow(
            title="Modalidade",
            model=Gtk.StringList.new([
                "Próximo horário",
                "Data específica",
                "Repetição semanal"
            ])
        )

        initial_date = now.date()

        if selected_date is not None:
            initial_date = selected_date

        if values.get("date"):
            try:
                initial_date = datetime.date.fromisoformat(
                    values["date"]
                )
            except (ValueError, TypeError):
                pass

        if values.get("days"):
            initial_mode = 2
        elif values.get("date") or selected_date:
            initial_mode = 1
        else:
            initial_mode = 0

        self.schedule_mode.set_selected(initial_mode)
        date_group.add(self.schedule_mode)

        self.date_row = Adw.ActionRow(title="Data")

        self.date_button = Gtk.MenuButton()
        self.date_button.set_valign(Gtk.Align.CENTER)

        self.calendar = Gtk.Calendar()
        self.calendar.select_day(
            GLib.DateTime.new_local(
                initial_date.year,
                initial_date.month,
                initial_date.day,
                12, 0, 0
            )
        )

        self.date_popover = Gtk.Popover()
        self.date_popover.set_child(self.calendar)

        self.date_button.set_popover(
            self.date_popover
        )

        self.date_button.set_label(
            initial_date.strftime("%d/%m/%Y")
        )

        self.calendar.connect(
            "day-selected", self.on_calendar_selected
        )

        self.date_row.add_suffix(self.date_button)
        date_group.add(self.date_row)

        content.append(date_group)


        repeat = Adw.PreferencesGroup(
            title="Repetição",
            description="Sem dias selecionados, "
                        "o alarme tocará uma única vez."
        )

        days_box = Gtk.Box(
            orientation=Gtk.Orientation.HORIZONTAL,
            spacing=4
        )
        days_box.set_homogeneous(True)

        self.days = []

        for index, name in enumerate(
            ["S", "T", "Q", "Q", "S", "S", "D"]
        ):
            button = Gtk.ToggleButton(label=name)

            button.set_tooltip_text([
                "Segunda-feira",
                "Terça-feira",
                "Quarta-feira",
                "Quinta-feira",
                "Sexta-feira",
                "Sábado",
                "Domingo"
            ][index])

            button.set_active(
                index in values.get("days", [])
            )

            days_box.append(button)
            self.days.append(button)

        self.repeat_group = repeat
        repeat.add(days_box)
        content.append(repeat)

        self.schedule_mode.connect(
            "notify::selected",
            self.on_schedule_changed
        )

        self.on_schedule_changed()

        if alarm:
            delete = Gtk.Button(
                label="Excluir alarme"
            )
            delete.add_css_class("destructive-action")
            delete.connect("clicked", self.delete)
            content.append(delete)

    def on_color_changed(self, button, key):
        if button.get_active():
            self.selected_color = key

            if hasattr(self, "color_label"):
                self.color_label.set_text(
                    COLORS[key][0]
                )

    def on_calendar_selected(self, calendar):
        date = calendar.get_date()

        self.date_button.set_label(
            date.format("%d/%m/%Y")
        )

        self.date_popover.popdown()

    def on_schedule_changed(self, *_args):
        mode = self.schedule_mode.get_selected()

        self.date_row.set_visible(mode == 1)
        self.repeat_group.set_visible(mode == 2)

    def stop_preview(self, *_args):
        if self.preview_audio is not None:
            self.preview_audio.dispose()
            self.preview_audio = None

    def sound_changed(self, *_args):
        self.stop_preview()
        sound_id = self.sound_ids[self.sound.get_selected()]
        self.preview_button.set_sensitive(
            sound_id != "silent"
        )

    def preview_sound(self, _button):
        self.stop_preview()
        sound_id = self.sound_ids[self.sound.get_selected()]

        if sound_id == "silent":
            return

        from audio import AlarmAudio

        self.preview_audio = AlarmAudio()
        self.preview_audio.start(sound_id, repeat=False)

    def save(self, _button):
        self.hour.update()
        self.minute.update()

        alarm = {
            "id": (
                self.alarm["id"] if self.alarm
                else str(uuid.uuid4())
            ),
            "name": (
                self.name.get_text().strip()
                or "Alarme"
            ),
            "hour": self.hour.get_value_as_int(),
            "minute": self.minute.get_value_as_int(),
            "days": [
                index
                for index, button in enumerate(self.days)
                if button.get_active()
            ],
            "color": self.selected_color,
            "date": (
                self.calendar.get_date().format("%Y-%m-%d")
                if self.schedule_mode.get_selected() == 1
                else None
            ),
            "sound": (
                self.sound_ids[self.sound.get_selected()]
                != "silent"
            ),
            "sound_id": (
                self.sound_ids[self.sound.get_selected()]
            ),
            "enabled": (
                self.alarm.get("enabled", True)
                if self.alarm else True
            )
        }

        mode = self.schedule_mode.get_selected()

        if mode != 2:
            alarm["days"] = []

        elif not alarm["days"]:
            warning = Adw.AlertDialog(
                heading="Selecione os dias",
                body="Escolha pelo menos um dia da semana."
            )
            warning.add_response("ok", "OK")
            warning.set_close_response("ok")
            warning.present(self)
            return

        if alarm["date"] and alarm["enabled"]:
            trigger = datetime.datetime.combine(
                datetime.date.fromisoformat(alarm["date"]),
                datetime.time(
                    alarm["hour"], alarm["minute"]
                )
            )

            if trigger <= datetime.datetime.now():
                warning = Adw.AlertDialog(
                    heading="Data ou horário inválido",
                    body="Escolha uma data e um horário futuros."
                )
                warning.add_response("ok", "OK")
                warning.set_close_response("ok")
                warning.present(self)
                return

        if self.on_save(alarm):
            self.close()

    def delete(self, _button):
        if self.on_delete(self.alarm["id"]):
            self.close()
