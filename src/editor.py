# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import datetime
import uuid
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw


class AlarmEditor(Adw.Dialog):

    def __init__(self, alarm, on_save, on_delete):
        super().__init__()

        self.alarm = alarm
        self.on_save = on_save
        self.on_delete = on_delete

        self.set_title(
            "Editar alarme" if alarm else "Novo alarme"
        )
        self.set_content_width(400)
        self.set_content_height(480)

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

        repeat.add(days_box)
        content.append(repeat)

        if alarm:
            delete = Gtk.Button(
                label="Excluir alarme"
            )
            delete.add_css_class("destructive-action")
            delete.connect("clicked", self.delete)
            content.append(delete)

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

        if self.on_save(alarm):
            self.close()

    def delete(self, _button):
        if self.on_delete(self.alarm["id"]):
            self.close()
