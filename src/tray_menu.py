# SPDX-License-Identifier: GPL-3.0-or-later

import datetime

from gi.repository import Gio, GLib
from scheduler import next_alarm

MENU_PATH = "/MenuBar"
MENU_INTERFACE = "com.canonical.dbusmenu"

MENU_XML = """
<node>
  <interface name="com.canonical.dbusmenu">
    <method name="GetLayout">
      <arg type="i" direction="in"/>
      <arg type="i" direction="in"/>
      <arg type="as" direction="in"/>
      <arg type="u" direction="out"/>
      <arg type="(ia{sv}av)" direction="out"/>
    </method>
    <method name="GetGroupProperties">
      <arg type="ai" direction="in"/>
      <arg type="as" direction="in"/>
      <arg type="a(ia{sv})" direction="out"/>
    </method>
    <method name="GetProperty">
      <arg type="i" direction="in"/>
      <arg type="s" direction="in"/>
      <arg type="v" direction="out"/>
    </method>
    <method name="Event">
      <arg type="i" direction="in"/>
      <arg type="s" direction="in"/>
      <arg type="v" direction="in"/>
      <arg type="u" direction="in"/>
    </method>
    <method name="EventGroup">
      <arg type="a(isvu)" direction="in"/>
      <arg type="ai" direction="out"/>
    </method>
    <method name="AboutToShow">
      <arg type="i" direction="in"/>
      <arg type="b" direction="out"/>
    </method>
    <method name="AboutToShowGroup">
      <arg type="ai" direction="in"/>
      <arg type="ai" direction="out"/>
      <arg type="ai" direction="out"/>
    </method>
    <property name="Version" type="u" access="read"/>
    <property name="TextDirection" type="s" access="read"/>
    <property name="Status" type="s" access="read"/>
    <property name="IconThemePath" type="as" access="read"/>
    <signal name="LayoutUpdated">
      <arg type="u"/>
      <arg type="i"/>
    </signal>
  </interface>
</node>
"""


class TrayMenu:

    def __init__(self, connection, app):
        self.connection = connection
        self.app = app
        self.revision = 1

        self.items = {
            0: {
                "children-display": GLib.Variant(
                    "s", "submenu"
                ),
            },
            1: self.item("Abrir Simple Alarms"),
            2: self.item("Adicionar alarme"),
            3: {
                "type": GLib.Variant("s", "separator"),
                "visible": GLib.Variant("b", True),
            },
            4: self.item("Sair"),
            5: self.item("Pomodoro"),
            6: self.item("Preferências"),
            7: self.item("Simple Alarms"),
            8: self.item("Nenhum alarme ativo"),
            9: {
                "type": GLib.Variant("s", "separator"),
                "visible": GLib.Variant("b", True),
            },
            10: {
                "type": GLib.Variant("s", "separator"),
                "visible": GLib.Variant("b", True),
            },
        }

        for item_id in (7, 8):
            self.items[item_id]["enabled"] = GLib.Variant(
                "b", False
            )

        self.node = Gio.DBusNodeInfo.new_for_xml(
            MENU_XML
        )

        self.registration = connection.register_object(
            MENU_PATH,
            self.node.interfaces[0],
            self.on_method,
            self.get_property,
            None
        )

    @staticmethod
    def item(label):
        return {
            "label": GLib.Variant("s", label),
            "enabled": GLib.Variant("b", True),
            "visible": GLib.Variant("b", True),
        }

    def refresh_next_alarm(self):
        now = datetime.datetime.now()
        triggers = []

        if self.app.window is not None:
            triggers = [
                next_alarm(alarm, now)
                for alarm in self.app.window.alarms
            ]

        triggers = [t for t in triggers if t is not None]

        if not triggers:
            label = "Nenhum alarme ativo"
        else:
            trigger = min(triggers)

            if trigger.date() == now.date():
                day = "hoje"
            elif trigger.date() == (
                now.date() + datetime.timedelta(days=1)
            ):
                day = "amanhã"
            else:
                day = trigger.strftime("%d/%m")

            label = (
                f"Próximo alarme: {day}, "
                f"{trigger:%H:%M}"
            )

        old_label = self.items[8]["label"].unpack()

        if old_label == label:
            return False

        self.items[8]["label"] = GLib.Variant("s", label)
        self.revision += 1

        self.connection.emit_signal(
            None,
            MENU_PATH,
            MENU_INTERFACE,
            "LayoutUpdated",
            GLib.Variant("(ui)", (self.revision, 0))
        )

        return True

    def properties(self, item_id, names):
        props = self.items.get(item_id, {})

        if names:
            return {
                key: value
                for key, value in props.items()
                if key in names
            }

        return props

    def layout(self, item_id, depth, names):
        children = []

        if item_id == 0 and depth != 0:
            for child in (7, 8, 9, 1, 2, 5, 3, 6, 10, 4):
                children.append(
                    GLib.Variant(
                        "(ia{sv}av)",
                        (
                            child,
                            self.properties(child, names),
                            []
                        )
                    )
                )

        return (
            item_id,
            self.properties(item_id, names),
            children
        )

    def activate_item(self, item_id):
        if item_id == 1:
            self.app.activate()

        elif item_id == 2:
            self.app.activate()
            self.app.window.view_stack.set_visible_child_name(
                "alarms"
            )
            self.app.window.open_editor()

        elif item_id == 5:
            self.app.activate()
            self.app.window.view_stack.set_visible_child_name(
                "pomodoro"
            )

        elif item_id == 6:
            self.app.show_preferences()

        elif item_id == 4:
            self.app.quit()

        return GLib.SOURCE_REMOVE

    def on_method(
        self, connection, sender, path,
        interface, method, parameters, invocation
    ):
        args = parameters.unpack()

        if method == "GetLayout":
            item_id, depth, names = args

            invocation.return_value(
                GLib.Variant(
                    "(u(ia{sv}av))",
                    (
                        self.revision,
                        self.layout(item_id, depth, names)
                    )
                )
            )

        elif method == "GetGroupProperties":
            ids, names = args

            if not ids:
                ids = list(self.items)

            result = [
                (i, self.properties(i, names))
                for i in ids
                if i in self.items
            ]

            invocation.return_value(
                GLib.Variant("(a(ia{sv}))", (result,))
            )

        elif method == "GetProperty":
            item_id, name = args
            value = self.items.get(item_id, {}).get(name)

            if value is None:
                invocation.return_dbus_error(
                    MENU_INTERFACE + ".Error",
                    "Unknown property"
                )
            else:
                invocation.return_value(
                    GLib.Variant("(v)", (value,))
                )

        elif method == "Event":
            item_id, event, data, timestamp = args
            invocation.return_value(None)

            if event == "clicked":
                GLib.idle_add(
                    self.activate_item, item_id
                )

        elif method == "EventGroup":
            events = args[0]

            invocation.return_value(
                GLib.Variant("(ai)", ([],))
            )

            for item_id, event, data, timestamp in events:
                if event == "clicked":
                    GLib.idle_add(
                        self.activate_item, item_id
                    )

        elif method == "AboutToShow":
            changed = self.refresh_next_alarm()
            invocation.return_value(
                GLib.Variant("(b)", (changed,))
            )

        elif method == "AboutToShowGroup":
            invocation.return_value(
                GLib.Variant("(aiai)", ([], []))
            )

        else:
            invocation.return_dbus_error(
                MENU_INTERFACE + ".Error",
                "Unknown method"
            )

    def get_property(
        self, connection, sender, path,
        interface, name
    ):
        return {
            "Version": GLib.Variant("u", 3),
            "TextDirection": GLib.Variant("s", "ltr"),
            "Status": GLib.Variant("s", "normal"),
            "IconThemePath": GLib.Variant("as", []),
        }.get(name)

    def close(self):
        if self.registration:
            self.connection.unregister_object(
                self.registration
            )
            self.registration = None
