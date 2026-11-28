# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

from gi.repository import Adw

from background import request_autostart


class PreferencesDialog(Adw.PreferencesDialog):

    def __init__(self, app):
        super().__init__()

        self.app = app
        self.rows = {}
        self.updating = False

        self.set_title("Preferências")

        page = Adw.PreferencesPage(
            title="Geral",
            icon_name="preferences-system-symbolic"
        )

        self.add(page)

        behavior = Adw.PreferencesGroup(
            title="Comportamento"
        )

        page.add(behavior)

        self.add_switch(
            behavior,
            "run_in_background",
            "Executar em segundo plano",
            "Manter os alarmes ativos ao fechar a janela."
        )

        self.add_switch(
            behavior,
            "show_tray",
            "Mostrar ícone na bandeja",
            "Exibir o despertador na barra superior."
        )

        startup = Adw.PreferencesGroup(
            title="Inicialização"
        )

        page.add(startup)

        self.add_switch(
            startup,
            "autostart",
            "Iniciar automaticamente",
            "Executar ao entrar na sessão do sistema."
        )

        self.add_switch(
            startup,
            "start_hidden",
            "Iniciar em segundo plano",
            "Não abrir a janela na inicialização automática."
        )

        self.refresh_controls()

    def add_switch(
        self, group, key, title, subtitle
    ):
        row = Adw.SwitchRow(
            title=title,
            subtitle=subtitle
        )

        row.set_active(self.app.settings[key])

        row.connect(
            "notify::active",
            self.on_changed,
            key
        )

        self.rows[key] = row
        group.add(row)

    def refresh_controls(self):
        self.rows["start_hidden"].set_sensitive(
            self.app.settings["autostart"]
            and self.app.settings["run_in_background"]
        )

    def restore(self, key):
        self.updating = True

        try:
            self.rows[key].set_active(
                self.app.settings[key]
            )
        finally:
            self.updating = False

        self.refresh_controls()

    def on_changed(self, row, _param, key):
        if self.updating:
            return

        value = row.get_active()

        if key == "autostart":
            row.set_sensitive(False)

            def completed(success, message):
                if success:
                    if not self.app.change_setting(key, value):
                        self.restore(key)

                        self.add_toast(
                            Adw.Toast.new(
                                "Não foi possível salvar a preferência."
                            )
                        )
                else:
                    self.restore(key)

                    self.add_toast(
                        Adw.Toast.new(
                            message or "Autorização não concedida."
                        )
                    )

                row.set_sensitive(True)
                self.refresh_controls()

            request_autostart(value, completed)
            return

        if not self.app.change_setting(key, value):
            self.restore(key)

        self.refresh_controls()
