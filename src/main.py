#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later


import datetime
import locale
import sys
from pathlib import Path

from storage import load_alarms, save_alarms
from editor import AlarmEditor
from pomodoro import Pomodoro
from scheduler import next_alarm, due_alarms
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw, Gio, GLib

from calendar_view import CalendarView
from colors import alarm_color
from scheduler import alarm_date

APP_ID = "io.github.mariolp_380.SimpleAlarms"
VERSION = "0.9.0-rc1"

try:
    locale.setlocale(locale.LC_TIME, "")
except locale.Error:
    pass


class AlarmsWindow(Adw.ApplicationWindow):

    def __init__(self, application):
        super().__init__(application=application)

        self.set_title("Simple Alarms")
        self.set_default_size(580, 740)

        toolbar = Adw.ToolbarView()
        self.set_content(toolbar)

        header = Adw.HeaderBar()
        header.set_decoration_layout("close:")
        toolbar.add_top_bar(header)

        add_button = Gtk.Button.new_from_icon_name(
            "list-add-symbolic"
        )
        add_button.set_tooltip_text("Adicionar alarme")
        add_button.connect("clicked", self.on_add_alarm)
        header.pack_start(add_button)

        menu = Gio.Menu()
        menu.append("Preferências", "app.preferences")
        menu.append("Sobre o Simple Alarms", "app.about")
        menu.append("Sair", "app.quit")

        menu_button = Gtk.MenuButton()
        menu_button.set_icon_name("open-menu-symbolic")
        menu_button.set_menu_model(menu)
        header.pack_end(menu_button)

        self.toast_overlay = Adw.ToastOverlay()
        self.view_stack = Adw.ViewStack()
        toolbar.set_content(self.view_stack)

        self.view_stack.add_titled_with_icon(
            self.toast_overlay,
            "alarms",
            "Alarmes",
            "alarm-symbolic"
        )

        # Calendário de alarmes.
        self.calendar_view = CalendarView(
            get_alarms=lambda: getattr(self, "alarms", []),
            on_edit=self.open_editor,
            on_add=lambda date: self.open_editor(
                selected_date=date
            ),
            initial_mode=application.settings.get(
                "calendar_mode", "month"
            ),
            on_mode_changed=self.save_calendar_mode
        )

        calendar_clamp = Adw.Clamp()
        calendar_clamp.set_maximum_size(560)
        calendar_clamp.set_vexpand(True)
        calendar_clamp.set_child(self.calendar_view)

        self.view_stack.add_titled_with_icon(
            calendar_clamp,
            "calendar",
            "Calendário",
            "x-office-calendar-symbolic"
        )

        self.pomodoro = Pomodoro(
            self.on_pomodoro_finished
        )

        self.view_stack.add_titled_with_icon(
            self.pomodoro,
            "pomodoro",
            "Pomodoro",
            "simple-alarms-tomato-symbolic"
        )

        switcher = Adw.ViewSwitcher()
        switcher.set_stack(self.view_stack)
        switcher.set_policy(
            Adw.ViewSwitcherPolicy.WIDE
        )

        header.set_title_widget(switcher)

        self.view_stack.connect(
            "notify::visible-child-name",
            lambda *_: add_button.set_visible(
                self.view_stack.get_visible_child_name()
                in ("alarms", "calendar")
            )
        )

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(
            Gtk.PolicyType.NEVER,
            Gtk.PolicyType.AUTOMATIC
        )
        self.toast_overlay.set_child(scroll)

        clamp = Adw.Clamp()
        clamp.set_maximum_size(520)
        scroll.set_child(clamp)

        content = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=12
        )

        content.set_margin_top(16)
        content.set_margin_bottom(16)
        content.set_margin_start(20)
        content.set_margin_end(20)

        clamp.set_child(content)

        self.clock_label = Gtk.Label()
        self.clock_label.add_css_class("clock-display")
        content.append(self.clock_label)

        self.date_label = Gtk.Label()
        self.date_label.add_css_class("dim-label")
        content.append(self.date_label)

        self.countdown_label = Gtk.Label()
        self.countdown_label.add_css_class("dim-label")
        self.countdown_label.set_wrap(True)
        content.append(self.countdown_label)

        separator = Gtk.Separator(
            orientation=Gtk.Orientation.HORIZONTAL
        )
        content.append(separator)

        self.empty_page = Adw.StatusPage()
        self.empty_page.add_css_class("compact")
        self.empty_page.set_icon_name("alarm-symbolic")
        self.empty_page.set_title("Nenhum alarme")
        self.empty_page.set_description(
            "Adicione um alarme para começar."
        )
        self.empty_page.set_vexpand(True)

        empty_button = Gtk.Button(
            label="Adicionar alarme"
        )
        empty_button.add_css_class("suggested-action")
        empty_button.add_css_class("pill")
        empty_button.set_halign(Gtk.Align.CENTER)
        empty_button.connect("clicked", self.on_add_alarm)

        self.empty_page.set_child(empty_button)
        content.append(self.empty_page)

        self.alarm_group = Adw.PreferencesGroup(
            title="Meus alarmes"
        )
        content.append(self.alarm_group)

        self.alarm_rows = []
        self.storage_available = True

        try:
            self.alarms = load_alarms()
        except (OSError, ValueError) as exc:
            self.alarms = []
            self.storage_available = False
            self.toast_overlay.add_toast(
                Adw.Toast.new(
                    "Não foi possível carregar os alarmes."
                )
            )
            print(exc, file=sys.stderr)

        self.refresh_alarms()

        warning = Gtk.Label(
            label="Os alarmes continuam funcionando "
                  "em segundo plano ao fechar a janela."
        )
        warning.set_wrap(True)
        warning.set_justify(Gtk.Justification.CENTER)
        warning.add_css_class("dim-label")
        warning.add_css_class("caption")
        content.append(warning)
        self.background_warning = warning
        self.update_background_warning()

        self.audio = None
        self.last_check = datetime.datetime.now()
        self.pending_alarms = []
        self.active_alarm = None
        self.current_alarm = None
        self.snooze_sources = set()

        self.update_clock()

        self.clock_source = GLib.timeout_add_seconds(
            1, self.update_clock
        )

        self.connect("close-request", self.on_close)

    def update_background_warning(self):
        enabled = self.get_application().settings[
            "run_in_background"
        ]

        if enabled:
            message = (
                "Os alarmes continuam funcionando "
                "em segundo plano ao fechar a janela."
            )
        else:
            message = (
                "Fechar a janela encerra o aplicativo "
                "e interrompe os alarmes."
            )

        self.background_warning.set_text(message)

    def update_clock(self):
        now = datetime.datetime.now()

        self.clock_label.set_text(
            now.strftime("%H:%M:%S")
        )

        date_text = now.strftime(
            "%A, %d de %B"
        ).capitalize()

        self.date_label.set_text(date_text)

        self.pomodoro.tick()
        self.check_alarms(now)
        self.update_countdown(now)
        self.update_calendar_time(now)

        app = self.get_application()

        if app.tray is not None:
            app.tray.menu.refresh_next_alarm()

        return GLib.SOURCE_CONTINUE

    def update_calendar_time(self, now):
        minute = now.replace(second=0, microsecond=0)

        previous = getattr(
            self, "_calendar_last_minute", None
        )

        if previous == minute:
            return

        self._calendar_last_minute = minute

        calendar_view = getattr(
            self, "calendar_view", None
        )

        if calendar_view is None:
            return

        if previous is not None:
            if previous.date() != now.date():
                if calendar_view.selected_date == previous.date():
                    calendar_view.selected_date = now.date()

        calendar_view.refresh()

    def on_pomodoro_finished(self):
        alarm = {
            "id": "pomodoro",
            "name": "Pomodoro concluído",
            "sound": True,
            "days": [],
            "enabled": False
        }

        self.pending_alarms.append(
            (alarm, datetime.datetime.now())
        )

        self.show_next_alarm()

    def update_countdown(self, now):
        triggers = [
            next_alarm(alarm, now)
            for alarm in self.alarms
        ]

        triggers = [
            trigger for trigger in triggers
            if trigger is not None
        ]

        if not triggers:
            self.countdown_label.set_text(
                "Nenhum alarme ativo"
            )
            return

        seconds = max(
            1, int((min(triggers) - now).total_seconds())
        )

        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)

        if hours:
            text = f"{hours}h {minutes:02d}min"
        elif minutes:
            text = f"{minutes}min {seconds:02d}s"
        else:
            text = f"{seconds}s"

        self.countdown_label.set_text(
            f"Próximo alarme em {text}"
        )

    def check_alarms(self, now):
        since = self.last_check
        self.last_check = now

        for alarm, trigger in due_alarms(
            self.alarms, since, now
        ):
            if not alarm.get("days"):
                updated = [
                    dict(a, enabled=False)
                    if a["id"] == alarm["id"] else a
                    for a in self.alarms
                ]

                if self.persist(updated):
                    self.refresh_alarms()
                else:
                    self.alarms = updated
                    self.refresh_alarms()

            self.pending_alarms.append(
                (dict(alarm), trigger)
            )

        self.show_next_alarm()

    def show_next_alarm(self):
        if self.active_alarm is not None:
            return

        if not self.pending_alarms:
            return

        alarm, trigger = self.pending_alarms.pop(0)

        dialog = Adw.AlertDialog(
            heading=alarm.get("name", "Alarme"),
            body=trigger.strftime("%H:%M")
                 + "\nAdiar, silenciar ou dispensar o alarme."
        )

        dialog.add_response("snooze1", "1 minuto")
        dialog.add_response("snooze5", "5 minutos")
        dialog.add_response("snooze10", "10 minutos")
        dialog.add_response("mute", "Silenciar")
        dialog.add_response("dismiss", "Dispensar")

        dialog.set_response_appearance(
            "dismiss",
            Adw.ResponseAppearance.SUGGESTED
        )

        dialog.set_close_response("dismiss")
        dialog.connect(
            "response", self.on_alarm_response
        )

        self.active_alarm = dialog
        self.current_alarm = alarm
        self.present()
        dialog.present(self)

        if alarm.get("sound", True):
            self.start_audio(
                alarm.get("sound_id", "classic")
            )

    def start_audio(self, sound_id="classic"):
        if self.audio is None:
            from audio import AlarmAudio
            self.audio = AlarmAudio()

        self.audio.start(sound_id)

    def stop_audio(self):
        if self.audio is not None:
            self.audio.dispose()
            self.audio = None

    def schedule_snooze(self, alarm, minutes):
        alarm = dict(alarm)
        source = 0

        def ring_again():
            self.snooze_sources.discard(source)

            self.pending_alarms.append(
                (alarm, datetime.datetime.now())
            )

            self.show_next_alarm()
            return GLib.SOURCE_REMOVE

        source = GLib.timeout_add_seconds(
            minutes * 60, ring_again
        )

        self.snooze_sources.add(source)

        self.toast_overlay.add_toast(
            Adw.Toast.new(
                f"Alarme adiado por {minutes} min"
            )
        )

    def on_alarm_response(self, dialog, response):
        self.stop_audio()

        alarm = self.current_alarm
        self.active_alarm = None
        self.current_alarm = None

        if response.startswith("snooze") and alarm:
            minutes = int(response.removeprefix("snooze"))
            self.schedule_snooze(alarm, minutes)

        elif response == "mute" and alarm:
            muted = Adw.AlertDialog(
                heading=alarm.get("name", "Alarme"),
                body="Alarme silenciado."
            )

            muted.add_response("snooze1", "1 minuto")
            muted.add_response("snooze5", "5 minutos")
            muted.add_response("snooze10", "10 minutos")
            muted.add_response("dismiss", "Dispensar")

            muted.set_close_response("dismiss")
            muted.connect(
                "response", self.on_alarm_response
            )

            self.active_alarm = muted
            self.current_alarm = alarm
            muted.present(self)
            return

        GLib.idle_add(self.show_next_alarm)

    def refresh_alarms(self):
        for row in self.alarm_rows:
            self.alarm_group.remove(row)

        self.alarm_rows.clear()

        if hasattr(self, "calendar_view"):
            self.calendar_view.refresh()

        self.empty_page.set_visible(not self.alarms)
        self.alarm_group.set_visible(bool(self.alarms))

        day_names = [
            "Seg", "Ter", "Qua", "Qui",
            "Sex", "Sáb", "Dom"
        ]

        for alarm in sorted(
            self.alarms,
            key=lambda a: (a["hour"], a["minute"])
        ):
            time_text = (
                f'{alarm["hour"]:02d}:'
                f'{alarm["minute"]:02d}'
            )

            days = alarm.get("days", [])

            if len(days) == 7:
                repeat = "Todos os dias"
            elif not days:
                date = alarm_date(alarm)

                if date is not None:
                    repeat = date.strftime("%d/%m/%Y")
                else:
                    repeat = "Alarme único"
            else:
                repeat = ", ".join(
                    day_names[d] for d in days
                )

            row = Adw.ActionRow(
                title=time_text,
                subtitle=f'{alarm["name"]} · {repeat}'
            )
            row.set_use_markup(False)
            row.add_css_class("alarm-row")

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
            edit.set_tooltip_text("Editar alarme")
            edit.connect(
                "clicked",
                lambda _button, a=alarm:
                    self.open_editor(a)
            )

            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            switch.set_active(alarm["enabled"])
            switch.connect(
                "notify::active",
                self.toggle_alarm,
                alarm
            )

            sound_enabled = alarm.get("sound", True)

            sound_icon = Gtk.Image.new_from_icon_name(
                "audio-volume-high-symbolic"
                if sound_enabled
                else "audio-volume-muted-symbolic"
            )

            sound_icon.set_valign(Gtk.Align.CENTER)

            sound_icon.set_tooltip_text(
                "Som ativado"
                if sound_enabled
                else "Som desativado"
            )

            if not sound_enabled:
                sound_icon.add_css_class("dim-label")

            row.add_suffix(sound_icon)
            row.add_suffix(edit)
            row.add_suffix(switch)

            self.alarm_group.add(row)
            self.alarm_rows.append(row)

    def persist(self, alarms):
        if not self.storage_available:
            self.toast_overlay.add_toast(
                Adw.Toast.new(
                    "Armazenamento indisponível."
                )
            )
            return False

        try:
            save_alarms(alarms)
        except OSError as exc:
            print(exc, file=sys.stderr)
            self.toast_overlay.add_toast(
                Adw.Toast.new(
                    "Não foi possível salvar."
                )
            )
            return False

        self.alarms = alarms
        return True

    def toggle_alarm(self, switch, _param, alarm):
        updated = [
            dict(a, enabled=switch.get_active())
            if a["id"] == alarm["id"] else a
            for a in self.alarms
        ]

        self.persist(updated)
        GLib.idle_add(self.refresh_alarms)

    def save_alarm(self, alarm):
        updated = [
            a for a in self.alarms
            if a["id"] != alarm["id"]
        ]

        updated.append(alarm)

        if not self.persist(updated):
            return False

        self.refresh_alarms()
        return True

    def delete_alarm(self, alarm_id):
        updated = [
            a for a in self.alarms
            if a["id"] != alarm_id
        ]

        if not self.persist(updated):
            return False

        self.refresh_alarms()
        return True

    def save_calendar_mode(self, mode):
        app = self.get_application()
        previous = app.settings.get(
            "calendar_mode", "month"
        )

        app.settings["calendar_mode"] = mode

        try:
            save_settings(app.settings)
        except OSError as error:
            app.settings["calendar_mode"] = previous
            print(f"Erro ao salvar modo do calendário: {error}")

    def open_editor(self, alarm=None, selected_date=None):
        editor = AlarmEditor(
            alarm,
            self.save_alarm,
            self.delete_alarm,
            selected_date=selected_date
        )
        editor.present(self)

    def on_add_alarm(self, _button):
        if self.view_stack.get_visible_child_name() == "calendar":
            self.open_editor(
                selected_date=self.calendar_view.selected_date
            )
        else:
            self.open_editor()

    def on_close(self, _window):
        app = self.get_application()
        if app.settings["run_in_background"]:
            self.set_visible(False)
        else:
            app.quit()
        return True

    def cleanup(self):
        for source in self.snooze_sources:
            GLib.source_remove(source)

        self.snooze_sources.clear()

        self.stop_audio()
        self.pending_alarms.clear()

        if self.clock_source:
            GLib.source_remove(self.clock_source)
            self.clock_source = 0




from tray import TrayIcon
from settings import load_settings, save_settings
from preferences import PreferencesDialog


class SimpleAlarms(Adw.Application):

    def __init__(self):
        super().__init__(
            application_id=APP_ID,
            flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE
        )

        self.add_main_option(
            "autostart",
            0,
            GLib.OptionFlags.NONE,
            GLib.OptionArg.NONE,
            "Inicialização automática",
            None
        )
        self.window = None
        self.tray = None
        self.settings = load_settings()

    def do_startup(self):
        Adw.Application.do_startup(self)
        self.hold()

        self.update_tray()

        css = Gtk.CssProvider()
        css.load_from_data(b"""
            .clock-display {
                font-size: 56px;
                font-weight: 300;
                font-feature-settings: "tnum";
            }
        """)

        from gi.repository import Gdk

        icon_theme = Gtk.IconTheme.get_for_display(
            Gdk.Display.get_default()
        )

        icon_paths = (
            Path(__file__).resolve().parent.parent / "data" / "icons",
            Path("/app/share/icons"),
        )

        for icon_path in icon_paths:
            if icon_path.is_dir():
                icon_theme.add_search_path(str(icon_path))

        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        preferences = Gio.SimpleAction.new("preferences", None)
        preferences.connect("activate", self.show_preferences)
        self.add_action(preferences)

        about = Gio.SimpleAction.new("about", None)
        about.connect("activate", self.show_about)
        self.add_action(about)

        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect(
            "activate", self.on_quit
        )
        self.add_action(quit_action)

        self.set_accels_for_action(
            "app.quit", ["<Control>q"]
        )

    def do_command_line(self, command_line):
        options = command_line.get_options_dict()

        automatic = options.contains("autostart")

        if (
            automatic
            and not command_line.get_is_remote()
            and self.settings["start_hidden"]
            and self.settings["run_in_background"]
        ):
            if self.window is None:
                self.window = AlarmsWindow(self)
        else:
            self.activate()

        return 0

    def do_activate(self):
        if self.window is None:
            self.window = AlarmsWindow(self)

        self.window.present()

    def update_tray(self):
        if self.settings["show_tray"]:
            if self.tray is None:
                try:
                    self.tray = TrayIcon(self)
                except GLib.Error as error:
                    print(f"Tray indisponível: {error}")
        elif self.tray is not None:
            self.tray.close()
            self.tray = None

    def change_setting(self, key, value):
        updated = self.settings.copy()
        updated[key] = bool(value)

        try:
            save_settings(updated)
        except OSError as error:
            print(f"Erro ao salvar preferências: {error}")
            return False

        self.settings = updated
        self.update_tray()

        if self.window is not None:
            self.window.update_background_warning()

        return True

    def show_preferences(self, *_args):
        self.activate()
        dialog = PreferencesDialog(self)
        dialog.present(self.window)

    def on_quit(self, *_args):
        self.quit()

    def do_shutdown(self):
        if self.tray is not None:
            self.tray.close()
            self.tray = None

        if self.window is not None:
            self.window.cleanup()

        self.release()
        Adw.Application.do_shutdown(self)

    def show_about(self, *_args):
        dialog = Adw.AboutDialog(
            application_name="Simple Alarms",
            application_icon=APP_ID,
            version=VERSION,
            developer_name="Mario Pontes",
            developers=["Mario Pontes"],
            copyright="© 2026 Mario Pontes",
            license_type=Gtk.License.GPL_3_0,
            comments="Despertador simples e nativo "
                     "para o GNOME."
        )

        dialog.add_acknowledgement_section(
            "Gravações sonoras",
            [
                "Filo gèn' — Rooster crowing (CC BY-SA 4.0)",
                "த*உழவன் — Lion roar (Public domain)"
            ]
        )

        dialog.add_link(
            "Gravação do galo",
            "https://commons.wikimedia.org/wiki/File:Rooster_crowing.ogg"
        )

        dialog.add_link(
            "Gravação do leão",
            "https://commons.wikimedia.org/wiki/File:Lion_raring-sound1TamilNadu178.ogg"
        )

        dialog.add_link(
            "Licença CC BY-SA 4.0",
            "https://creativecommons.org/licenses/by-sa/4.0/"
        )

        dialog.present(self.get_active_window())


if __name__ == "__main__":
    app = SimpleAlarms()
    sys.exit(app.run(sys.argv))
