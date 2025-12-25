import os
import gi

from utils import get_disks

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
gi.require_version("Gdk", "4.0")
from gi.repository import Gtk, Adw, Gio, Gdk
from loader import load_translation
from components.disk import Disk

from typing import cast

Adw.init()

class DiskApp(Adw.Application):
    def __init__(self):
        self.app_name = "com.mmaaxx.diskmanager"
        self.settings = Gio.Settings.new(self.app_name)
        self.style_manager = Adw.StyleManager.get_default()
        self.style_manager.connect("notify::dark", self.on_theme_changed)


        self.gtk_builder = Gtk.Builder()
        ui_path = os.path.join(os.path.dirname(__file__), "main.ui")
        self.gtk_builder.add_from_file(ui_path)

        self.load_css()

        self.t = load_translation()

        super().__init__(application_id=self.app_name)
        self.connect("activate", self.on_activate)

    def on_activate(self, app):
        self.window = self.build_main_window(app)

        self.window.remove_css_class("theme-dark")
        self.window.remove_css_class("theme-light")
        self.window.add_css_class("theme-dark" if self.style_manager.get_dark() else "theme-light")

        self.window.connect("close-request", self.on_close)
        self.window.present()

    def on_theme_changed(self, manager, pspec):
        self.window.remove_css_class("theme-dark")
        self.window.remove_css_class("theme-light")
        self.window.add_css_class("theme-dark" if manager.get_dark() else "theme-light")

    def build_main_window(self, app):
        win = cast(Adw.ApplicationWindow, self.gtk_builder.get_object("main_window"))
        win.set_application(app)
        win.set_title(self.t['title'])

        width = self.settings.get_int("width") or 800
        height = self.settings.get_int("height") or 600
        win.set_default_size(width, height)

        self.build_ui()
        return win

    def build_ui(self):
        # Заголовок
        header_bar = self.gtk_builder.get_object('header_bar')
        header_bar.set_title_widget(Gtk.Label(label=self.t['title']))
        main_box = self.gtk_builder.get_object('main_box')

        disks_list = self.gtk_builder.get_object('disks_list')

        for disk in get_disks():
            diskBox = Disk(disk)
            diskBox.add_css_class("disk_box")
            gesture = Gtk.GestureClick.new()
            gesture.connect("pressed", self.open_disk_page, disk)
            diskBox.add_controller(gesture)
            disks_list.append(diskBox)

    def open_disk_page(self, gesture, n_press, x, y, disk):
        info = disk['info']
        disk_title = f"{info.get('ID_VENDOR', '')} {info.get('ID_MODEL', '')} ({info.get('ID_REVISION', '')})"
        header_bar = self.gtk_builder.get_object('disk_header_bar')
        header_bar.set_title_widget(Gtk.Label(label=f"{self.t['title']} - {disk_title}"))
        self.window.set_title(f"{self.t['title']} - {disk_title}")
        self.nav = self.gtk_builder.get_object("nav_view")

        self.nav.push(self.gtk_builder.get_object("disk_page"))

    def on_close(self, *args):
        w, h = self.window.get_default_size()
        self.settings.set_int("width", w)
        self.settings.set_int("height", h)
        return False

    def load_css(self):
        css_provider = Gtk.CssProvider()
        style_path = os.path.join(os.path.dirname(__file__), "style.css")
        css_provider.load_from_path(style_path)

        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

app = DiskApp()
app.run()


