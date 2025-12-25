import locale
import os

import gi

from components.partition_bar import PartitionBar
from loader import load_translation
from utils import human_size

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, Adw, GLib, GdkPixbuf


def disk_param(name,value):
    box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
    label = Gtk.Label(label=name)
    label.add_css_class('label_name')
    box.append(label)
    label = Gtk.Label(label=value)
    label.add_css_class('label_value')
    box.append(label)
    return box


class Disk(Gtk.Box):
    def __init__(self, disk_data):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.t = load_translation()
        self.disk_data = disk_data

        # Перший рядок: картинка + список параметрів
        top_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=24)
        self.append(top_box)

        # Картинка
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # шлях до поточного файлу

        if disk_data['type'] == 'SSD':
            image_name = "ssd.png"
        elif disk_data['type'] == 'USB':
            image_name = "usb.png"
        else:
            image_name = "hdd.png"

        image_path = os.path.join(project_root, "images", image_name)
        image = Gtk.Image.new_from_file(image_path)
        image.set_size_request(100,100)
        top_box.append(image)

        # Стовпчик параметрів
        params_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        top_box.append(params_box)
        info = disk_data['info']

        params_box.append(disk_param(f"{self.t['model']}:", f"{info.get('ID_VENDOR', '')} {info.get('ID_MODEL', '')} ({info.get('ID_REVISION', '')})"))
        params_box.append(disk_param(f"{self.t['size']}:",f"{human_size(disk_data.get('size', 0))} ({locale.format_string("%d", disk_data.get('size', 0), grouping=True)} bytes)"))
        params_box.append(disk_param(f"{self.t['partition']}:",f"{'Master Boot Record' if info.get('ID_PART_TABLE_TYPE', '') == 'dos' else 'GUID Partition Table'}"))

        # Другий рядок: графічна лінія з розділами
        bar = PartitionBar(disk_data['partitions'])
        self.append(bar)

