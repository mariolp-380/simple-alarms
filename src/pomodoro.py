# SPDX-FileCopyrightText: 2026 Mario Pontes
# SPDX-License-Identifier: GPL-3.0-or-later

import math
import time
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Gtk, Adw


class Pomodoro(Gtk.Box):

    def __init__(self, on_finished):
        super().__init__(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=18
        )

        self.on_finished = on_finished
        self.duration = 20 * 60
        self.remaining = self.duration
        self.deadline = None

        self.set_margin_top(24)
        self.set_margin_bottom(24)
        self.set_margin_start(20)
        self.set_margin_end(20)
        self.set_valign(Gtk.Align.CENTER)

        overlay = Gtk.Overlay()
        overlay.set_halign(Gtk.Align.CENTER)

        self.ring = Gtk.DrawingArea()
        self.ring.set_content_width(230)
        self.ring.set_content_height(230)
        self.ring.set_draw_func(self.draw_ring)

        overlay.set_child(self.ring)

        center = Gtk.Box(
            orientation=Gtk.Orientation.VERTICAL,
            spacing=6
        )

        center.set_halign(Gtk.Align.CENTER)
        center.set_valign(Gtk.Align.CENTER)

        self.label = Gtk.Label(label="20:00")
        self.label.add_css_class("clock-display")
        center.append(self.label)

        self.status = Gtk.Label(label="Tempo de foco")
        self.status.add_css_class("dim-label")
        center.append(self.status)

        overlay.add_overlay(center)
        self.append(overlay)

        durations = Gtk.Box(spacing=4)
        durations.set_homogeneous(True)
        self.duration_buttons = []

        first = None

        for minutes in (5, 10, 20, 30):
            button = Gtk.ToggleButton(
                label=f"{minutes} min"
            )

            if first is None:
                first = button
            else:
                button.set_group(first)

            button.set_active(minutes == 20)

            button.connect(
                "toggled", self.select_duration, minutes
            )

            durations.append(button)
            self.duration_buttons.append(button)

        self.append(durations)

        self.start_button = Gtk.Button(label="Iniciar")
        self.start_button.add_css_class("suggested-action")
        self.start_button.add_css_class("pill")
        self.start_button.connect("clicked", self.toggle)
        self.append(self.start_button)

        reset = Gtk.Button(label="Reiniciar")
        reset.add_css_class("flat")
        reset.connect("clicked", self.reset)
        self.append(reset)

    def draw_ring(self, area, cr, width, height):
        radius = min(width, height) / 2 - 12
        x = width / 2
        y = height / 2

        cr.set_line_width(8)

        color = area.get_style_context().get_color()

        cr.set_source_rgba(
            color.red, color.green, color.blue, 0.12
        )

        cr.arc(x, y, radius, 0, 2 * math.pi)
        cr.stroke()

        fraction = max(
            0, min(1, self.remaining / self.duration)
        )

        cr.set_source_rgb(0.21, 0.52, 0.89)

        cr.arc(
            x, y, radius,
            -math.pi / 2,
            -math.pi / 2 + 2 * math.pi * fraction
        )

        cr.stroke()

    def select_duration(self, button, minutes):
        if not button.get_active():
            return

        self.duration = minutes * 60
        self.reset()

    def toggle(self, _button):
        if self.deadline is not None:
            self.remaining = max(
                0, self.deadline - time.monotonic()
            )

            self.deadline = None
            self.start_button.set_label("Continuar")
            self.status.set_text("Pausado")

        else:
            if self.remaining <= 0:
                self.remaining = self.duration

            self.deadline = (
                time.monotonic() + self.remaining
            )

            self.start_button.set_label("Pausar")
            self.status.set_text("Em foco")

            for button in self.duration_buttons:
                button.set_sensitive(False)

        self.refresh()

    def reset(self, *_args):
        self.deadline = None
        self.remaining = self.duration

        self.start_button.set_label("Iniciar")
        self.status.set_text("Tempo de foco")

        for button in self.duration_buttons:
            button.set_sensitive(True)

        self.refresh()

    def tick(self):
        if self.deadline is None:
            return

        self.remaining = max(
            0, self.deadline - time.monotonic()
        )

        if self.remaining <= 0:
            self.deadline = None
            self.start_button.set_label("Iniciar")
            self.status.set_text("Tempo concluído")

            for button in self.duration_buttons:
                button.set_sensitive(True)

            self.refresh()
            self.on_finished()
            return

        self.refresh()

    def refresh(self):
        seconds = math.ceil(self.remaining)
        minutes, seconds = divmod(seconds, 60)

        self.label.set_text(
            f"{minutes:02d}:{seconds:02d}"
        )

        self.ring.queue_draw()
