# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import uuid

from gi.repository import Gio, GLib

BUS_NAME = "org.freedesktop.portal.Desktop"
OBJECT_PATH = "/org/freedesktop/portal/desktop"
INTERFACE = "org.freedesktop.portal.Background"
REQUEST_INTERFACE = "org.freedesktop.portal.Request"


def request_autostart(enabled, callback):
    try:
        connection = Gio.bus_get_sync(
            Gio.BusType.SESSION, None
        )
    except GLib.Error as error:
        callback(False, str(error))
        return

    print(f"[Portal] Autostart solicitado: {enabled}", flush=True)

    token = "simple_alarms_" + uuid.uuid4().hex

    sender = connection.get_unique_name()[1:].replace(
        ".", "_"
    )

    request_path = (
        "/org/freedesktop/portal/desktop/request/"
        f"{sender}/{token}"
    )

    options = {
        "handle_token": GLib.Variant("s", token),
        "reason": GLib.Variant(
            "s",
            "Manter os alarmes disponíveis após entrar na sessão."
        ),
        "autostart": GLib.Variant("b", enabled),
        "commandline": GLib.Variant(
            "as", ["simple-alarms", "--autostart"]
        ),
        "dbus-activatable": GLib.Variant("b", False),
    }

    state = {
        "subscription": 0,
        "finished": False,
    }

    def finish(success, message=""):
        if state["finished"]:
            return

        state["finished"] = True

        if state["subscription"]:
            connection.signal_unsubscribe(
                state["subscription"]
            )

        print(f"[Portal] Sucesso: {success}", flush=True)
        print(f"[Portal] Mensagem: {message}", flush=True)
        callback(success, message)

    def on_response(
        _connection, _sender, _path,
        _interface, _signal, parameters, _data
    ):
        response, results = parameters.unpack()
        print(f"[Portal] Resposta: {response}", flush=True)
        print(f"[Portal] Resultados: {results}", flush=True)

        if response != 0:
            finish(False, "Solicitação cancelada ou recusada.")
            return

        actual = results.get("autostart")

        if actual != enabled:
            finish(
                False,
                "O portal não confirmou a configuração solicitada."
            )
            return

        finish(True)

    state["subscription"] = connection.signal_subscribe(
        BUS_NAME,
        REQUEST_INTERFACE,
        "Response",
        request_path,
        None,
        Gio.DBusSignalFlags.NONE,
        on_response,
        None
    )

    def on_requested(conn, result, *_args):
        try:
            reply = conn.call_finish(result)
            print(f"[Portal] Handle: {reply.unpack()}", flush=True)
            print(f"[Portal] Esperado: {request_path}", flush=True)
        except GLib.Error as error:
            finish(False, str(error))

    connection.call(
        BUS_NAME,
        OBJECT_PATH,
        INTERFACE,
        "RequestBackground",
        GLib.Variant("(sa{sv})", ("", options)),
        GLib.VariantType.new("(o)"),
        Gio.DBusCallFlags.NONE,
        -1,
        None,
        on_requested,
        None
    )
