import os
import random

import gi

from loader import load_translation
from utils import human_size, hex_to_rgb_coeff, rounded_rect

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, Adw, GLib, GdkPixbuf


class PartitionBar(Gtk.DrawingArea):
    def __init__(self, partitions):
        super().__init__()
        self.t = load_translation()
        self.partitions = partitions  # список словників з info про розділи
        self.set_content_width(400)
        self.set_content_height(100)
        self.set_draw_func(self.on_draw)

        self.hovered_partition = None

        self.motion = Gtk.EventControllerMotion.new()
        self.motion.connect("motion", self.on_motion)
        self.add_controller(self.motion)

    def on_draw(self, area, context, width, height):
        total_size = sum(p['size'] for p in self.partitions)

        x = 0
        colors = self.get_partition_colors(self.partitions)
        border_radius = 8
        border_width = 3
        for i, p in enumerate(self.partitions):
            w = (p['size'] / total_size) * width
            color = hex_to_rgb_coeff(colors[i])
            fill_ratio = p['used_data']['used_ratio']

            rounded_rect(context, x, 0, w, height, border_radius)
            context.save()
            context.clip()

            # колір заповненого сегменту
            context.set_source_rgb(color[0] * 0.6, color[1] * 0.6, color[2] * 0.6)
            context.rectangle(x, 0, w*fill_ratio, height)
            context.fill()

            # колір порожньої частини
            context.set_source_rgb(color[0], color[1], color[2])
            context.rectangle(x + w * fill_ratio, 0, w * (1 - fill_ratio), height)
            context.fill()

            context.restore()

            # контур
            context.set_source_rgb(0.7, 0.7, 0.7)  # сірий
            context.set_line_width(border_width)
            rounded_rect(context, x + 1.5, 1.5, w - border_width, height - border_width, border_radius)
            context.stroke()

            # надпис з назвою
            context.set_source_rgb(1, 1, 1)
            context.select_font_face("Sans", 0, 0)
            context.set_font_size(12)
            context.move_to(x + 5, height - 10)
            context.show_text(p['name'])

            x += w

        return False

    def on_motion(self, controller, x, y):
        # перевіряємо, на якому розділі курсор
        width = self.get_allocated_width()
        total_size = sum(p['size'] for p in self.partitions)
        acc = 0
        hovered = None
        for p in self.partitions:
            w = (p['size'] / total_size) * width
            if acc <= x <= acc + w:
                hovered = p
                break
            acc += w

        if hovered != self.hovered_partition:
            self.hovered_partition = hovered
            if hovered:
                tooltip_text = (
                    f"<span line_height='1.5'><b>{hovered['name']}</b>\n"
                    f"{hovered['mountpoint']}\n"
                    f"{self.t['total']}: {human_size(hovered['size'])}\n"
                    f"{self.t['used']}: {human_size(hovered['used_data']['used'])} ({hovered['used_data']['used']/hovered['size']*100:.1f}%)\n"
                    f"{self.t['free']}: {human_size(hovered['used_data']['free'])} ({hovered['used_data']['free']/hovered['size']*100:.1f}%)\n"
                    f"{self.t['type']}: {hovered.get('fstype', '?')}</span>"
                )
                self.set_tooltip_markup(tooltip_text)
            else:
                self.set_tooltip_text(None)

    def get_partition_colors(self, partitions):
        base_colors = [
            '#26c6da',
            '#ef5350',
            '#ec407a',
            '#ab47bc',
            '#7e57c2',
            '#5c6bc0',
            '#29b6f6',
            '#26a69a',
            '#66bb6a',
            '#9ccc65',
            '#d4e157',
            '#ffee58',
            '#ffca28',
            '#ffa726',
            '#ff7043',
            '#42a5f5'
        ]

        colors = []
        rnd = random.Random(42)  # константне зерно
        available = base_colors.copy()

        for p in partitions:
            if not available:
                available = base_colors.copy()
            # Випадково, але детерміновано вибираємо колір
            idx = rnd.randrange(len(available))
            colors.append(available.pop(idx))
        return colors