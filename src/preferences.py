# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

from gi.repository import Adw


class PreferencesDialog(Adw.PreferencesDialog):

    def __init__(self, app):
        super().__init__()

        self.app = app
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
            title="Inicialização",
            description="Disponível em uma próxima etapa."
        )

        page.add(startup)

        self.add_switch(
            startup,
            "autostart",
            "Iniciar automaticamente",
            "Executar ao entrar na sessão.",
            available=False
        )

        self.add_switch(
            startup,
            "start_hidden",
            "Iniciar em segundo plano",
            "Não abrir a janela na inicialização automática.",
            available=False
        )

    def add_switch(
        self, group, key, title, subtitle,
        available=True
    ):
        row = Adw.SwitchRow(
            title=title,
            subtitle=subtitle
        )

        row.set_active(self.app.settings[key])
        row.set_sensitive(available)

        row.connect(
            "notify::active",
            self.on_changed,
            key
        )

        group.add(row)

    def on_changed(self, row, _param, key):
        if not self.app.change_setting(
            key, row.get_active()
        ):
            row.set_active(self.app.settings[key])
