# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

from pathlib import Path
import gi

gi.require_version("Gst", "1.0")

from gi.repository import Gst, GLib

Gst.init(None)

DEFAULT_SOUND = (
    Path(__file__).resolve().parent.parent
    / "sounds" / "alarm.wav"
)


SOUNDS = {
    "classic": "alarm.wav",
    "rooster": "rooster.ogg",
    "lion": "lion.ogg"
}


class AlarmAudio:

    def __init__(self):
        self.player = Gst.ElementFactory.make(
            "playbin", "alarm-player"
        )

        if self.player is None:
            raise RuntimeError("GStreamer indisponível")

        self.bus = self.player.get_bus()
        self.bus.add_signal_watch()
        self.handler = self.bus.connect("message", self.on_message)

        self.repeat = True
        self.active = False
        self.repeat_source = 0
        self.limit_source = 0

    def start(self, sound_id="classic", repeat=True):
        self.stop()

        self.repeat = repeat

        sound = DEFAULT_SOUND.parent / SOUNDS.get(
            sound_id, "alarm.wav"
        )

        self.player.set_property(
            "uri", sound.as_uri()
        )
        self.player.set_property("volume", 1.0)

        self.active = True
        self.limit_source = GLib.timeout_add_seconds(
            600, self.on_limit
        )

        self.play()

    def play(self):
        self.repeat_source = 0

        if self.active:
            self.player.set_state(Gst.State.NULL)
            self.player.set_state(Gst.State.PLAYING)

        return GLib.SOURCE_REMOVE

    def on_message(self, _bus, message):
        if message.type == Gst.MessageType.EOS:
            self.player.set_state(Gst.State.NULL)

            if not self.repeat:
                self.stop()
                return

            if self.active and not self.repeat_source:
                self.repeat_source = GLib.timeout_add(
                    300, self.play
                )

        elif message.type == Gst.MessageType.ERROR:
            error, debug = message.parse_error()
            print("Erro de áudio:", error, debug)
            self.stop()

    def on_limit(self):
        self.limit_source = 0
        self.stop()
        return GLib.SOURCE_REMOVE

    def stop(self):
        self.active = False

        for name in ("repeat_source", "limit_source"):
            source = getattr(self, name)

            if source:
                GLib.source_remove(source)
                setattr(self, name, 0)

        self.player.set_state(Gst.State.NULL)

    def dispose(self):
        self.stop()

        self.bus.disconnect(self.handler)
        self.bus.remove_signal_watch()

        self.bus = None
        self.player = None
