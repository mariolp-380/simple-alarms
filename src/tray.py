# SPDX-License-Identifier: GPL-3.0-or-later

from gi.repository import Gio, GLib
from tray_menu import TrayMenu, MENU_PATH

INTERFACE = "org.kde.StatusNotifierItem"
WATCHER = "org.kde.StatusNotifierWatcher"
PATH = "/StatusNotifierItem"

XML = """
<node>
  <interface name="org.kde.StatusNotifierItem">
    <method name="Activate">
      <arg type="i" direction="in"/>
      <arg type="i" direction="in"/>
    </method>
    <method name="SecondaryActivate">
      <arg type="i" direction="in"/>
      <arg type="i" direction="in"/>
    </method>
    <method name="ContextMenu">
      <arg type="i" direction="in"/>
      <arg type="i" direction="in"/>
    </method>
    <property name="Category" type="s" access="read"/>
    <property name="Id" type="s" access="read"/>
    <property name="Title" type="s" access="read"/>
    <property name="Status" type="s" access="read"/>
    <property name="IconName" type="s" access="read"/>
    <property name="Menu" type="o" access="read"/>
    <property name="ItemIsMenu" type="b" access="read"/>
    <property name="WindowId" type="i" access="read"/>
    <property name="IconPixmap" type="a(iiay)" access="read"/>
    <property name="ToolTip" type="(sa(iiay)ss)" access="read"/>
    <signal name="NewIcon"/>
    <signal name="NewStatus">
      <arg type="s"/>
    </signal>
  </interface>
</node>
"""


class TrayIcon:

    def __init__(self, app):
        self.app = app
        self.connection = Gio.bus_get_sync(
            Gio.BusType.SESSION, None
        )

        self.node = Gio.DBusNodeInfo.new_for_xml(XML)

        self.registration = self.connection.register_object(
            PATH,
            self.node.interfaces[0],
            self.on_method,
            self.get_property,
            None
        )

        self.menu = TrayMenu(self.connection, self.app)

        self.watch_id = Gio.bus_watch_name_on_connection(
            self.connection,
            WATCHER,
            Gio.BusNameWatcherFlags.NONE,
            self.on_watcher,
            None
        )

    def on_watcher(self, connection, name, owner):
        connection.call(
            WATCHER,
            "/StatusNotifierWatcher",
            WATCHER,
            "RegisterStatusNotifierItem",
            GLib.Variant("(s)", (PATH,)),
            None,
            Gio.DBusCallFlags.NONE,
            5000,
            None,
            self.on_registered,
            None
        )

    def on_registered(self, connection, result, *_args):
        try:
            connection.call_finish(result)
            print("Simple Alarms: tray registrada.")
        except GLib.Error as error:
            print(f"Simple Alarms: erro na tray: {error}")

    def on_method(
        self, connection, sender, path,
        interface, method, parameters, invocation
    ):
        if method in (
            "Activate", "SecondaryActivate", "ContextMenu"
        ):
            self.app.activate()

        invocation.return_value(None)

    def get_property(
        self, connection, sender, path,
        interface, name
    ):
        properties = {
            "Category": GLib.Variant(
                "s", "ApplicationStatus"
            ),
            "Id": GLib.Variant("s", "simple-alarms"),
            "Title": GLib.Variant("s", "Simple Alarms"),
            "Status": GLib.Variant("s", "Active"),
            "IconName": GLib.Variant(
                "s", "alarm-symbolic"
            ),
            "Menu": GLib.Variant("o", MENU_PATH),
            "ItemIsMenu": GLib.Variant("b", True),
            "WindowId": GLib.Variant("i", 0),
            "IconPixmap": GLib.Variant("a(iiay)", []),
            "ToolTip": GLib.Variant(
                "(sa(iiay)ss)",
                (
                    "alarm-symbolic",
                    [],
                    "Simple Alarms",
                    "Alarmes e Pomodoro"
                )
            ),
        }

        return properties.get(name)

    def close(self):
        self.menu.close()

        if self.watch_id:
            Gio.bus_unwatch_name(self.watch_id)
            self.watch_id = None

        if self.registration:
            self.connection.unregister_object(
                self.registration
            )
            self.registration = None
