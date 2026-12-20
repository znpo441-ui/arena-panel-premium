
import os
import shutil
import socket
import threading
import time
import random
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.storage.jsonstore import JsonStore


# =====================================
# ARENA PANEL PREMIUM v1.0
# =====================================

Window.clearcolor = (0.015, 0.035, 0.085, 1)

BLUE = (0.02, 0.38, 0.95, 1)
DARK = (0.015, 0.035, 0.085, 1)
CARD = (0.055, 0.105, 0.20, 1)
WHITE = (0.95, 0.97, 1, 1)
MUTED = (0.60, 0.72, 0.90, 1)
GREEN = (0.10, 0.90, 0.50, 1)
LANGUAGE = "en"
PERSIAN_TEXT = {
    "Aim": "نشانه",
    "Misc": "متفرقه",
    "Performance": "عملکرد",
    "Touch Test": "تست لمس",
    "Sensitivity": "حساسیت",
    "Settings": "تنظیمات",
    "MODULE STATUS": "وضعیت ماژول",
    "Ready to use!": "آماده استفاده!",
    "Queue: idle": "صف: آماده",
    "RUN QUEUE": "اجرای صف",
    "STOP": "توقف",
    "CLEAR": "پاک کردن",
    "Countdown duration": "مدت شمارش معکوس",
    "Sequential task execution enabled.": "اجرای ترتیبی فعال است.",
    "SETTINGS": "تنظیمات",
    "DEVICE PERFORMANCE": "عملکرد دستگاه",
    "DEVICE CPU": "پردازنده",
    "RAM USED": "حافظه RAM",
    "STORAGE USED": "فضای ذخیره‌سازی",
    "REFRESH RATE": "نرخ نوسازی",
    "BATTERY": "باتری",
    "NETWORK LATENCY": "تأخیر شبکه",
    "BACKGROUND APPS": "برنامه‌های پس‌زمینه",
    "TAKE SCREENSHOT OF THIS APP": "گرفتن اسکرین‌شات از برنامه",
    "OPEN TOUCH TEST": "رفتن به تست لمس",
    "ABOUT RAM MANAGEMENT": "درباره مدیریت RAM",
    "TOUCHSCREEN TEST": "تست صفحه لمسی",
    "RESET TEST": "شروع دوباره تست",
    "SENSITIVITY SETTINGS": "تنظیمات حساسیت",
    "CONTROL AREA": "محدوده کنترل",
    "Enable sensitivity profile": "فعال‌کردن نمایه حساسیت",
    "Touch acceleration preference": "ترجیح شتاب لمس",
    "Y sensitivity": "حساسیت Y",
    "X sensitivity": "حساسیت X",
    "Focus zone size": "اندازه ناحیه تمرکز",
    "THEME": "پوسته",
    "System": "سیستم",
    "Light": "روشن",
    "Dark": "تیره",
    "ACCENT COLOR": "رنگ اصلی",
    "Animations": "پویانمایی",
    "Floating background circles": "دایره‌های متحرک پس‌زمینه",
    "Keep screen on": "روشن نگه‌داشتن صفحه",
    "While Arena Panel is open": "تا وقتی برنامه باز است",
    "Language": "زبان",
    "Language (reopen app to apply)": "زبان (برای اعمال، برنامه را دوباره باز کنید)",
    "Restarts the app to apply": "برای اعمال، برنامه را دوباره باز کنید",
    "English": "انگلیسی",
    "Persian": "فارسی",
    "Apply": "اعمال",
    "Cancel": "لغو",
    "Save": "ذخیره",
    "ON": "روشن",
    "OFF": "خاموش",
    "Left": "چپ",
    "All": "همه",
    "Right": "راست",
    "Focus": "تمرکز",
    "HIDDEN EDGE ROTATION": "چرخش مخفی از لبه صفحه",
    "Rotation gestures are invisible and use a small area on the right edge.": "حرکت‌ها دیده نمی‌شوند و در ناحیه کوچکی از لبه راست عمل می‌کنند.",
    "Horizontal swipe rotation": "چرخش با کشیدن افقی",
    "Vertical swipe rotation": "چرخش با کشیدن عمودی",
    "Left/up rotates left; right/down rotates right. Choose each axis angle separately.": "کشیدن چپ/بالا، چرخش به چپ؛ راست/پایین، چرخش به راست. زاویه هر محور جداگانه انتخاب می‌شود.",
    "ENABLE HIDDEN EDGE ROTATION": "فعال‌کردن چرخش مخفی لبه",
    "DISABLE HIDDEN EDGE ROTATION": "غیرفعال‌کردن چرخش مخفی",
    "Hidden edge rotation is active.": "چرخش مخفی لبه فعال است.",
    "Hidden edge rotation is off.": "چرخش مخفی لبه خاموش است.",
    "Could not activate hidden rotation. Check overlay permission.": "چرخش مخفی فعال نشد. مجوز نمایش روی برنامه‌ها را بررسی کن.",
    "Allow display over other apps, return here, then enable the hidden area.": "اجازه نمایش روی برنامه‌های دیگر را بده، برگرد و ناحیه مخفی را فعال کن.",
    "Requires Shizuku and display-over-other-apps permission.": "به شیزوکو و مجوز نمایش روی برنامه‌های دیگر نیاز دارد.",
}


def translate(text):
    value = str(text)
    if LANGUAGE == "fa":
        return PERSIAN_TEXT.get(value, value)
    return value

MODULES = {
    "Aim": [
        ("Aim Profile", "Local profile status"),
        ("Scope Reminder", "Local scope reminder"),
        ("Sensitivity Notes", "Local setup notes"),
    ],
    "Misc": [
        ("Session Timer", "Session management"),
        ("Focus Mode", "Focus status"),
        ("Quick Checklist", "Local checklist"),
    ]
}


# =====================================
# UI HELPERS
# =====================================

def make_label(text, size=14, color=None,
               bold=False, height=35):

    return Label(
        text=translate(text),
        font_size=dp(size),
        color=WHITE if color is None else color,
        bold=bold,
        size_hint_y=None,
        height=dp(height),
        halign="left",
        valign="middle"
    )


def make_button(text, callback=None,
                color=None, height=45):

    btn = Button(
        text=translate(text),
        size_hint_y=None,
        height=dp(height),
        background_normal="",
        background_down="",
        background_color=BLUE if color is None else color,
        color=WHITE,
        bold=True,
        font_size=dp(13)
    )

    if callback:
        btn.bind(on_release=callback)

    return btn


class TouchTestSurface(Widget):

    def __init__(self, on_update, **kwargs):
        super().__init__(**kwargs)
        self.on_update = on_update
        self.active_touches = {}
        self.covered_cells = set()
        self.total_touches = 0
        self.max_fingers = 0
        self.move_samples = 0
        self.first_move_at = None

        with self.canvas.before:
            Color(*CARD)
            self.background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)]
            )
        self.bind(
            pos=self.sync_background,
            size=self.sync_background
        )

    def sync_background(self, *args):
        self.background.pos = self.pos
        self.background.size = self.size

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return super().on_touch_down(touch)

        touch.grab(self)
        self.total_touches += 1
        x, y = touch.pos
        with self.canvas:
            Color(0.35, 0.82, 1, 0.9)
            marker = Ellipse(
                pos=(x - dp(5), y - dp(5)),
                size=(dp(10), dp(10))
            )
            Color(0.35, 0.82, 1, 0.8)
            trail = Line(points=[x, y], width=dp(2))
        self.active_touches[touch.uid] = {
            "marker": marker,
            "trail": trail,
            "points": [x, y],
            "moves": 0,
        }
        self.max_fingers = max(self.max_fingers, len(self.active_touches))
        self.record_coverage(x, y)
        self.report()
        return True

    def on_touch_move(self, touch):
        if touch.grab_current is not self:
            return super().on_touch_move(touch)

        state = self.active_touches.get(touch.uid)
        if state is None:
            return True
        x, y = touch.pos
        state["marker"].pos = (x - dp(5), y - dp(5))
        state["points"].extend((x, y))
        state["trail"].points = state["points"]
        state["moves"] += 1
        self.move_samples += 1
        if self.first_move_at is None:
            self.first_move_at = time.monotonic()
        self.record_coverage(x, y)
        self.report()
        return True

    def on_touch_up(self, touch):
        if touch.grab_current is not self:
            return super().on_touch_up(touch)
        touch.ungrab(self)
        self.active_touches.pop(touch.uid, None)
        self.report()
        return True

    def record_coverage(self, x, y):
        if self.width <= 0 or self.height <= 0:
            return
        column = min(3, max(0, int((x - self.x) / self.width * 4)))
        row = min(3, max(0, int((y - self.y) / self.height * 4)))
        self.covered_cells.add((column, row))

    def report(self):
        elapsed = (
            time.monotonic() - self.first_move_at
            if self.first_move_at is not None
            else 0
        )
        move_rate = (
            self.move_samples / elapsed
            if elapsed > 0
            else 0
        )
        self.on_update(
            touches=self.total_touches,
            fingers=self.max_fingers,
            coverage=len(self.covered_cells),
            move_rate=move_rate
        )

    def reset_test(self, *args):
        self.active_touches.clear()
        self.covered_cells.clear()
        self.total_touches = 0
        self.max_fingers = 0
        self.move_samples = 0
        self.first_move_at = None
        self.canvas.clear()
        self.report()


class AnimatedCircles(Widget):

    def __init__(self, enabled=True, **kwargs):
        super().__init__(**kwargs)
        self.circles = []
        self.animation_event = None
        self.bind(size=self.layout_circles)

        colors = (
            (0.25, 0.67, 1, 0.42),
            (0.72, 0.82, 0.94, 0.28),
            (0.46, 0.74, 1, 0.34),
            (0.88, 0.92, 0.98, 0.22),
        )
        for _ in range(24):
            diameter = dp(random.randint(4, 14))
            with self.canvas:
                Color(*random.choice(colors))
                circle = Ellipse(
                    pos=(0, 0),
                    size=(diameter, diameter)
                )
            self.circles.append({
                "shape": circle,
                "x": random.random(),
                "y": random.random(),
                "vx": random.uniform(-0.025, 0.025),
                "vy": random.uniform(-0.025, 0.025),
            })
        self.layout_circles()
        self.set_animations(enabled)

    def layout_circles(self, *args):
        for item in self.circles:
            diameter = item["shape"].size[0]
            item["shape"].pos = (
                item["x"] * max(0, self.width - diameter),
                item["y"] * max(0, self.height - diameter)
            )

    def animate(self, dt):
        for item in self.circles:
            item["x"] = (item["x"] + item["vx"] * dt) % 1
            item["y"] = (item["y"] + item["vy"] * dt) % 1
        self.layout_circles()

    def set_animations(self, enabled):
        if enabled and self.animation_event is None:
            self.animation_event = Clock.schedule_interval(
                self.animate, 1 / 30
            )
        elif not enabled and self.animation_event is not None:
            self.animation_event.cancel()
            self.animation_event = None

    def on_stop(self):
        self.set_animations(False)


class ColorSwatch(Widget):

    def __init__(self, color, callback, selected=False, **kwargs):
        super().__init__(**kwargs)
        self.callback = callback
        self.swatch_color = color
        self.selected = selected
        with self.canvas:
            Color(*self.swatch_color)
            self.circle = Ellipse()
            Color(*(WHITE if selected else MUTED))
            self.outline = Line(circle=(0, 0, 1), width=dp(2 if selected else 1))
        self.bind(pos=self.sync_graphics, size=self.sync_graphics)
        self.sync_graphics()

    def sync_graphics(self, *args):
        diameter = min(self.width, self.height)
        pos = (
            self.center_x - diameter / 2,
            self.center_y - diameter / 2
        )
        self.circle.pos = pos
        self.circle.size = (diameter, diameter)
        self.outline.circle = (
            self.center_x, self.center_y, max(0, diameter / 2 - dp(1))
        )

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.callback()
            return True
        return super().on_touch_down(touch)


# =====================================
# QUEUE MANAGER
# =====================================

class TaskQueue:

    def __init__(self, app):

        self.app = app
        self.pending = []
        self.current = None

        self.duration = 5
        self.remaining = 0

        self.running = False
        self.event = None

        self.total = 0
        self.completed = 0

    def add(self, name):

        if name == self.current:
            return

        if name not in self.pending:
            self.pending.append(name)

        self.app.update_status()

    def remove(self, name):

        if name in self.pending:
            self.pending.remove(name)

        self.app.update_status()

    def start(self):

        if self.running:
            self.app.notify("Queue is already running")
            return

        if not self.pending:
            self.app.notify("Queue is empty!")
            return

        self.running = True

        self.total = len(self.pending)
        self.completed = 0

        self.next_task()

    def next_task(self):

        if not self.pending:

            self.running = False
            self.current = None

            self.app.progress.value = 100
            self.app.queue_info.text = "ALL TASKS COMPLETED"

            self.app.notify("All tasks completed!")
            self.app.update_status()

            return

        self.current = self.pending.pop(0)
        self.remaining = self.duration

        self.app.notify(
            "Starting: " + self.current
        )

        self.tick(0)

    def tick(self, dt):

        if not self.running:
            return

        if self.current is None:
            return

        self.app.queue_info.text = (
            f"Running: {self.current} | "
            f"{self.remaining}s remaining"
        )

        progress = (
            self.completed / max(1, self.total)
        ) * 100

        self.app.progress.value = progress

        if self.remaining <= 0:

            finished = self.current

            self.app.notify(
                finished + " completed!"
            )

            self.completed += 1
            self.current = None

            self.next_task()
            return

        self.remaining -= 1

        self.event = Clock.schedule_once(
            self.tick, 1
        )

    def stop(self):

        if self.event:
            self.event.cancel()
            self.event = None

        if self.current:
            self.app.notify(
                self.current + " stopped"
            )

        self.current = None
        self.running = False

        self.app.queue_info.text = "QUEUE STOPPED"
        self.app.progress.value = 0

        self.app.update_status()

    def clear(self):

        self.stop()

        self.pending.clear()

        self.app.queue_info.text = "QUEUE CLEARED"
        self.app.progress.value = 0

        self.app.update_status()


# =====================================
# MAIN APP
# =====================================

class ArenaPanel(App):
    def build(self):

        self.title = "ARENA PANEL PREMIUM"

        self.active = {}
        self.switches = {}

        for tab in MODULES:
            for name, description in MODULES[tab]:
                self.active[name] = False

        self.queue = TaskQueue(self)

        self.settings_store = JsonStore(
            os.path.join(self.user_data_dir, "settings.json")
        )
        self.game_settings = {
            "enabled": True,
            "acceleration": True,
            "area": "Right",
            "sensitivity_x": 1.78,
            "sensitivity_y": 1.92,
            "focus_size": 50,
        }
        if self.settings_store.exists("game_settings"):
            self.game_settings.update(
                self.settings_store.get("game_settings")
            )
        self.ui_settings = {
            "theme": "System",
            "accent": "0A84FF",
            "animations": True,
            "keep_screen_on": False,
            "language": "en",
        }
        if self.settings_store.exists("ui_settings"):
            self.ui_settings.update(
                self.settings_store.get("ui_settings")
            )
        self.rotation_settings = {
            "horizontal_degrees": 90,
            "vertical_degrees": 90,
        }
        if self.settings_store.exists("rotation_settings"):
            saved_rotation_settings = self.settings_store.get(
                "rotation_settings"
            )
            for axis in ("horizontal", "vertical"):
                key = f"{axis}_degrees"
                value = saved_rotation_settings.get(
                    key, saved_rotation_settings.get("degrees", 90)
                )
                try:
                    value = int(value)
                except (TypeError, ValueError):
                    value = 90
                self.rotation_settings[key] = value
        for axis in ("horizontal", "vertical"):
            key = f"{axis}_degrees"
            if self.rotation_settings[key] not in (90, 180, 270):
                self.rotation_settings[key] = 90
        global LANGUAGE
        LANGUAGE = (
            "fa" if self.ui_settings["language"] == "fa" else "en"
        )
        try:
            self.accent_color = self.color_from_hex(
                self.ui_settings["accent"]
            )
        except ValueError:
            self.ui_settings["accent"] = "0A84FF"
            self.accent_color = self.color_from_hex("0A84FF")
        self.apply_theme_colors(initial=True)

        try:
            self.cpu_sample = self.read_cpu_counters()
        except (OSError, ValueError, IndexError):
            self.cpu_sample = None
        self.metric_labels = {}
        self.rotate_landscape = False
        self.shizuku_bridge = None
        self.shizuku_poll_event = None
        self.shizuku_poll_elapsed = 0
        self.own_package_name = None
        self.pending_rotation_overlay = False
        self.rotation_overlay_active = False
        self.rotation_toggle_button = None
        self.current_tab = "Aim"
        self.network_probe_running = False
        self.network_probe_elapsed = 30

        self.root = FloatLayout()
        self.background_circles = AnimatedCircles(
            enabled=self.ui_settings["animations"]
        )
        self.root.add_widget(self.background_circles)
        self.main = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(9)
        )
        self.root.add_widget(self.main)

        self.rotate_button = make_button(
            "↻",
            self.toggle_orientation,
            (0.02, 0.38, 0.60, 1),
            48
        )
        self.rotate_button.size_hint = (None, None)
        self.rotate_button.size = (dp(48), dp(48))
        self.rotate_button.pos_hint = {
            "right": 0.99,
            "center_y": 0.5
        }
        self.root.add_widget(self.rotate_button)

        # HEADER

        header = BoxLayout(
            size_hint_y=None,
            height=dp(65)
        )

        title_box = BoxLayout(
            orientation="vertical"
        )

        title_box.add_widget(
            make_label(
                "ARENA PANEL",
                24, WHITE, True, 35
            )
        )

        title_box.add_widget(
            make_label(
                "PREMIUM v1.0",
                12, BLUE, True, 25
            )
        )

        header.add_widget(title_box)

        header.add_widget(
            make_label(
                "● LIVE",
                15, GREEN, True, 40
            )
        )

        self.main.add_widget(header)

        # TABS

        tabs = BoxLayout(
            size_hint=(None, 1),
            height=dp(45),
            spacing=dp(6)
        )
        tabs.bind(minimum_width=tabs.setter("width"))
        tab_scroll = ScrollView(
            size_hint_y=None,
            height=dp(45),
            do_scroll_x=True,
            do_scroll_y=False,
            bar_width=dp(2)
        )
        tab_scroll.add_widget(tabs)
        self.tab_buttons = []

        for tab in [
            "Aim", "Misc", "Performance", "Touch Test", "Sensitivity", "Settings"
        ]:

            button = make_button(
                tab,
                lambda btn, t=tab: self.show_tab(t),
                BLUE if tab == "Aim" else CARD
            )
            button.size_hint_x = None
            button.width = dp(92)
            button.font_size = dp(11)
            tabs.add_widget(button)
            self.tab_buttons.append((tab, button))

        self.main.add_widget(tab_scroll)

        # STATUS CARD

        self.status_card = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(85),
            padding=dp(12),
            spacing=dp(3)
        )

        with self.status_card.canvas.before:

            Color(*BLUE)

            self.status_bg = RoundedRectangle(
                pos=self.status_card.pos,
                size=self.status_card.size,
                radius=[dp(15)]
            )

        self.status_card.bind(
            pos=self.sync_status,
            size=self.sync_status
        )

        self.status_title = make_label(
            "MODULE STATUS",
            16, WHITE, True
        )

        self.status_detail = make_label(
            "Ready to use!",
            12, WHITE
        )

        self.status_card.add_widget(
            self.status_title
        )

        self.status_card.add_widget(
            self.status_detail
        )

        self.main.add_widget(
            self.status_card
        )

        # CONTENT

        self.content = BoxLayout()

        self.main.add_widget(
            self.content
        )

        # QUEUE INFO

        self.queue_info = make_label(
            "Queue: idle",
            12, MUTED
        )

        self.main.add_widget(
            self.queue_info
        )

        # PROGRESS

        self.progress = ProgressBar(
            max=100,
            value=0,
            size_hint_y=None,
            height=dp(9)
        )

        self.main.add_widget(
            self.progress
        )

        # ACTION BUTTONS

        actions = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(6)
        )

        actions.add_widget(
            make_button(
                "RUN QUEUE",
                self.run_queue,
                BLUE
            )
        )

        actions.add_widget(
            make_button(
                "STOP",
                self.stop_queue,
                (0.75, 0.12, 0.20, 1)
            )
        )

        actions.add_widget(
            make_button(
                "CLEAR",
                self.clear_queue,
                CARD
            )
        )

        self.main.add_widget(actions)

        # FOOTER

        self.main.add_widget(
            make_label(
                "ARENA PANEL PREMIUM v1.0",
                10, MUTED, False, 20
            )
        )

        self.show_tab("Aim")

        self.metrics_event = Clock.schedule_interval(
            self.update_performance_metrics, 2
        )
        if self.ui_settings["keep_screen_on"]:
            self.set_keep_screen_on(True)

        return self.root

    def on_stop(self):
        if hasattr(self, "background_circles"):
            self.background_circles.on_stop()
        if getattr(self, "metrics_event", None):
            self.metrics_event.cancel()

    # =================================
    # STATUS CARD
    # =================================

    def sync_status(self, *args):

        self.status_bg.pos = self.status_card.pos
        self.status_bg.size = self.status_card.size

    def update_status(self):

        active_count = sum(
            self.active.values()
        )

        self.status_title.text = (
            f"MODULE STATUS | {active_count} ACTIVE"
        )

        self.status_detail.text = (
            f"{active_count} active | "
            f"{len(self.queue.pending)} queued"
        )

    @staticmethod
    def color_from_hex(value):
        value = str(value).strip().lstrip("#")
        if len(value) != 6 or any(
            character not in "0123456789abcdefABCDEF"
            for character in value
        ):
            raise ValueError("Enter a six-digit hex color")
        return tuple(
            int(value[index:index + 2], 16) / 255
            for index in (0, 2, 4)
        ) + (1,)

    def apply_theme_colors(self, initial=False):
        global BLUE, DARK, CARD, WHITE, MUTED, GREEN

        old_palette = {
            "accent": BLUE,
            "background": DARK,
            "card": CARD,
            "text": WHITE,
            "muted": MUTED,
            "green": GREEN,
        }
        theme = self.ui_settings["theme"]
        if theme == "System":
            try:
                from jnius import autoclass
                activity = autoclass(
                    "org.kivy.android.PythonActivity"
                ).mActivity
                configuration = autoclass(
                    "android.content.res.Configuration"
                )
                mode = int(
                    activity.getResources().getConfiguration().uiMode
                )
                theme = (
                    "Dark"
                    if mode & configuration.UI_MODE_NIGHT_MASK
                    == configuration.UI_MODE_NIGHT_YES
                    else "Light"
                )
            except Exception:
                theme = "Dark"

        BLUE = self.accent_color
        if theme == "Light":
            DARK = (0.96, 0.975, 0.995, 1)
            CARD = (0.98, 0.985, 0.995, 1)
            WHITE = (0.08, 0.12, 0.18, 1)
            MUTED = (0.35, 0.42, 0.50, 1)
            GREEN = (0.04, 0.56, 0.30, 1)
        else:
            DARK = (0.015, 0.035, 0.085, 1)
            CARD = (0.055, 0.105, 0.20, 1)
            WHITE = (0.95, 0.97, 1, 1)
            MUTED = (0.60, 0.72, 0.90, 1)
            GREEN = (0.10, 0.90, 0.50, 1)
        Window.clearcolor = DARK

        if initial or not hasattr(self, "root"):
            return

        new_palette = {
            "accent": BLUE,
            "background": DARK,
            "card": CARD,
            "text": WHITE,
            "muted": MUTED,
            "green": GREEN,
        }

        def recolor(value):
            for role, old_color in old_palette.items():
                if len(value) == 4 and all(
                    abs(float(value[index]) - old_color[index]) < 0.002
                    for index in range(4)
                ):
                    return new_palette[role]
            return value

        for widget in self.root.walk():
            if isinstance(widget, Button):
                widget.color = recolor(widget.color)
                widget.background_color = recolor(
                    widget.background_color
                )
            elif isinstance(widget, Label):
                widget.color = recolor(widget.color)
            if isinstance(widget, TextInput):
                widget.foreground_color = recolor(
                    widget.foreground_color
                )
                widget.hint_text_color = recolor(
                    widget.hint_text_color
                )
            for canvas in (
                widget.canvas,
                widget.canvas.before,
                widget.canvas.after
            ):
                for instruction in canvas.children:
                    if isinstance(instruction, Color):
                        instruction.rgba = recolor(instruction.rgba)

        if hasattr(self, "tab_buttons"):
            for tab, button in self.tab_buttons:
                button.background_color = (
                    BLUE if tab == self.current_tab else CARD
                )
        self.show_tab(self.current_tab)

    def save_ui_settings(self):
        self.settings_store.put("ui_settings", **self.ui_settings)

    def select_theme(self, theme):
        self.ui_settings["theme"] = theme
        self.save_ui_settings()
        self.apply_theme_colors()

    def select_accent(self, color_hex):
        try:
            self.accent_color = self.color_from_hex(color_hex)
        except ValueError as error:
            self.notify(str(error))
            return
        self.ui_settings["accent"] = color_hex.strip().lstrip("#").upper()
        self.save_ui_settings()
        self.apply_theme_colors()

    def apply_custom_accent(self, *args):
        self.select_accent(self.accent_input.text)

    def set_background_animations(self, enabled):
        self.ui_settings["animations"] = enabled
        self.save_ui_settings()
        self.background_circles.set_animations(enabled)

    def set_keep_screen_on(self, enabled):
        self.ui_settings["keep_screen_on"] = enabled
        self.save_ui_settings()
        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            params = autoclass("android.view.WindowManager$LayoutParams")
            window = activity.getWindow()
            if enabled:
                window.addFlags(params.FLAG_KEEP_SCREEN_ON)
            else:
                window.clearFlags(params.FLAG_KEEP_SCREEN_ON)
        except ImportError:
            self.notify("Keep screen on is available in the Android app.")
        except Exception as error:
            self.notify(f"Unable to change screen setting: {error}")

    def select_language(self, language):
        self.ui_settings["language"] = language
        self.save_ui_settings()
        for code, button in self.language_buttons.items():
            button.background_color = BLUE if code == language else CARD
        self.notify(
            "Language saved. Reopen the app to apply."
            if language == "en"
            else "زبان ذخیره شد؛ برای اعمال، برنامه را دوباره باز کنید."
        )

    # =================================
    # TAB SYSTEM
    # =================================

    def show_tab(self, tab):

        self.current_tab = tab
        self.content.clear_widgets()

        scroll = ScrollView(
            do_scroll_x=False
        )

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(9),
            padding=dp(3),
            size_hint_y=None
        )

        layout.bind(
            minimum_height=layout.setter("height")
        )

        if tab in ["Aim", "Misc"]:

            for name, description in MODULES[tab]:

                row = BoxLayout(
                    size_hint_y=None,
                    height=dp(65),
                    padding=dp(8),
                    spacing=dp(8)
                )

                with row.canvas.before:

                    Color(*CARD)

                    bg = RoundedRectangle(
                        pos=row.pos,
                        size=row.size,
                        radius=[dp(12)]
                    )

                row.bind(
                    pos=lambda obj, value, shape=bg:
                    setattr(shape, "pos", value),

                    size=lambda obj, value, shape=bg:
                    setattr(shape, "size", value)
                )

                text_box = BoxLayout(
                    orientation="vertical"
                )

                text_box.add_widget(
                    make_label(
                        name,
                        14, WHITE, True, 28
                    )
                )

                text_box.add_widget(
                    make_label(
                        description,
                        10, MUTED, False, 22
                    )
                )

                row.add_widget(text_box)

                toggle = ToggleButton(
                    text=translate(
                        "ON" if self.active[name] else "OFF"
                    ),
                    state="down" if self.active[name] else "normal",
                    size_hint=(None, None),
                    size=(dp(65), dp(38)),
                    background_normal="",
                    background_down="",
                    background_color=(
                        BLUE if self.active[name] else
                        (0.18, 0.25, 0.38, 1)
                    ),
                    color=WHITE,
                    bold=True
                )

                toggle.bind(
                    on_release=lambda btn, n=name:
                    self.toggle_module(n, btn)
                )

                self.switches[name] = toggle

                row.add_widget(toggle)

                layout.add_widget(row)

        elif tab == "Performance":
            self.build_performance_page(layout)

        elif tab == "Touch Test":
            self.build_touch_test_page(layout)

        elif tab == "Sensitivity":
            self.build_sensitivity_page(layout)

        else:

            layout.add_widget(
                make_label(
                    "SETTINGS",
                    19, WHITE, True
                )
            )

            layout.add_widget(
                make_label(
                    "Countdown duration",
                    13, MUTED
                )
            )

            choices = BoxLayout(
                size_hint_y=None,
                height=dp(45),
                spacing=dp(7)
            )

            for seconds in [5, 10, 15]:

                choices.add_widget(
                    make_button(
                        str(seconds) + " SEC",
                        lambda btn, s=seconds:
                        self.set_duration(s),
                        BLUE if self.queue.duration == seconds else CARD
                    )
                )

            layout.add_widget(choices)

            layout.add_widget(
                make_label(
                    "Sequential task execution enabled.",
                    12, MUTED
                )
            )

            layout.add_widget(
                make_label(
                    "This panel does not modify game files, "
                    "game memory or Android system settings.",
                    11, MUTED, False, 55
                )
            )
            self.build_ui_settings(layout)

        scroll.add_widget(layout)

        self.content.add_widget(scroll)

    def build_performance_page(self, layout):
        layout.add_widget(make_label("DEVICE PERFORMANCE", 19, WHITE, True))
        layout.add_widget(make_label(
            "Live readings from this device. These are not game-specific performance values.",
            11, MUTED, False, 44
        ))
        layout.add_widget(make_label(
            "Network latency is measured by a TCP connection to Cloudflare, not to the game server.",
            10, MUTED, False, 36
        ))

        metrics = GridLayout(
            cols=2,
            spacing=dp(8),
            size_hint_y=None,
            height=dp(234)
        )
        for key, title in (
            ("cpu", "DEVICE CPU"),
            ("ram", "RAM USED"),
            ("storage", "STORAGE USED"),
            ("refresh", "REFRESH RATE"),
            ("battery", "BATTERY"),
            ("network", "NETWORK LATENCY"),
        ):
            card = BoxLayout(
                orientation="vertical",
                padding=dp(5),
                spacing=dp(1)
            )
            with card.canvas.before:
                Color(*CARD)
                background = RoundedRectangle(
                    pos=card.pos,
                    size=card.size,
                    radius=[dp(12)]
                )
            card.bind(
                pos=lambda obj, value, shape=background:
                setattr(shape, "pos", value),
                size=lambda obj, value, shape=background:
                setattr(shape, "size", value)
            )
            card.add_widget(make_label(title, 9, MUTED, True, 21))
            value = make_label("Checking...", 14, WHITE, True, 34)
            card.add_widget(value)
            self.metric_labels[key] = value
            metrics.add_widget(card)
        layout.add_widget(metrics)
        self.device_info_label = make_label(
            "Device details unavailable",
            10, MUTED, False, 32
        )
        layout.add_widget(self.device_info_label)
        layout.add_widget(make_button(
            "TAKE SCREENSHOT OF THIS APP",
            self.capture_app_screenshot,
            CARD
        ))
        layout.add_widget(make_button(
            "OPEN TOUCH TEST",
            lambda *_: self.show_tab("Touch Test"),
            BLUE
        ))

        layout.add_widget(make_label(
            "Memory usage is managed by Android; apps cannot safely force-clear system RAM.",
            11, MUTED, False, 48
        ))
        layout.add_widget(make_button(
            "ABOUT RAM MANAGEMENT",
            lambda *_: self.notify(
                "Android manages RAM automatically. "
                "This app cannot safely stop other apps or clear system memory."
            ),
            CARD
        ))
        layout.add_widget(make_label(
            "BACKGROUND APPS",
            14, WHITE, True
        ))
        self.shizuku_status_label = make_label(
            "Start Shizuku, then connect and approve access.",
            11, MUTED, False, 42
        )
        layout.add_widget(self.shizuku_status_label)
        layout.add_widget(make_button(
            "CONNECT / REFRESH SHIZUKU",
            self.connect_shizuku,
            BLUE
        ))
        layout.add_widget(make_label(
            "HIDDEN EDGE ROTATION",
            13, WHITE, True
        ))
        layout.add_widget(make_label(
            "Rotation gestures are invisible and use a small area on the right edge.",
            10, MUTED, False, 36
        ))
        layout.add_widget(make_label(
            "Left/up rotates left; right/down rotates right. Choose each axis angle separately.",
            10, MUTED, False, 46
        ))
        self.add_rotation_setting_spinner(
            layout,
            "Horizontal swipe rotation",
            "horizontal_degrees",
            (90, 180, 270),
            lambda value: f"{value}°",
        )
        self.add_rotation_setting_spinner(
            layout,
            "Vertical swipe rotation",
            "vertical_degrees",
            (90, 180, 270),
            lambda value: f"{value}°",
        )
        self.rotation_toggle_button = ToggleButton(
            text=translate(
                "DISABLE HIDDEN EDGE ROTATION"
                if self.rotation_overlay_active
                else "ENABLE HIDDEN EDGE ROTATION"
            ),
            state="down" if self.rotation_overlay_active else "normal",
            size_hint_y=None,
            height=dp(44),
            background_normal="",
            background_down="",
            background_color=(
                BLUE if self.rotation_overlay_active else CARD
            ),
            color=WHITE,
            font_size=dp(12),
        )
        self.rotation_toggle_button.bind(
            on_release=self.on_rotation_overlay_toggle
        )
        layout.add_widget(self.rotation_toggle_button)
        layout.add_widget(make_label(
            "Requires Shizuku and display-over-other-apps permission.",
            10, MUTED, False, 36
        ))
        layout.add_widget(make_label(
            "Only running third-party apps are listed. Each stop needs confirmation.",
            11, MUTED, False, 42
        ))
        self.background_apps_box = BoxLayout(
            orientation="vertical",
            spacing=dp(6),
            size_hint_y=None
        )
        self.background_apps_box.bind(
            minimum_height=self.background_apps_box.setter("height")
        )
        layout.add_widget(self.background_apps_box)

        self.update_performance_metrics(0)
        self.start_network_probe()

    def build_touch_test_page(self, layout):
        layout.add_widget(make_label("TOUCHSCREEN TEST", 19, WHITE, True))
        layout.add_widget(make_label(
            "Drag across the surface. This measures touch events received by this app only.",
            11, MUTED, False, 46
        ))

        self.touch_test_labels = {}
        touch_metrics = GridLayout(
            cols=2,
            spacing=dp(6),
            size_hint_y=None,
            height=dp(84)
        )
        for key, title in (
            ("touches", "TOUCHES"),
            ("fingers", "MAX FINGERS"),
            ("coverage", "GRID CELLS"),
            ("sampling", "EVENT RATE"),
        ):
            value = make_label(f"{title}: 0", 11, WHITE, True, 38)
            self.touch_test_labels[key] = value
            touch_metrics.add_widget(value)
        layout.add_widget(touch_metrics)

        self.touch_surface = TouchTestSurface(
            self.update_touch_test,
            size_hint_y=None,
            height=dp(300)
        )
        layout.add_widget(self.touch_surface)
        layout.add_widget(make_button(
            "RESET TEST",
            self.touch_surface.reset_test,
            CARD
        ))
        layout.add_widget(make_label(
            "Coverage records the grid cells touched; event rate is measured while moving. "
            "This cannot repair hardware or inspect touches outside the app.",
            11, MUTED, False, 58
        ))
        layout.add_widget(make_button(
            "TAKE SCREENSHOT OF THIS APP",
            self.capture_app_screenshot,
            CARD
        ))

    def build_sensitivity_page(self, layout):
        layout.add_widget(make_label("SENSITIVITY SETTINGS", 19, WHITE, True))
        layout.add_widget(make_label(
            "Saved locally as setup notes; these controls do not change game settings.",
            11, MUTED, False, 42
        ))

        layout.add_widget(self.make_setting_toggle(
            "Enable sensitivity profile", "enabled"
        ))
        layout.add_widget(self.make_setting_toggle(
            "Touch acceleration preference", "acceleration"
        ))

        layout.add_widget(make_label("CONTROL AREA", 13, MUTED, True))
        areas = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(5)
        )
        self.area_buttons = {}
        for area in ("Left", "All", "Right", "Focus"):
            button = ToggleButton(
                text=area,
                group="sensitivity_area",
                state="down" if self.game_settings["area"] == area else "normal",
                background_normal="",
                background_down="",
                background_color=(
                    BLUE if self.game_settings["area"] == area else CARD
                ),
                color=WHITE,
                font_size=dp(11)
            )
            button.bind(
                on_release=lambda btn, selected=area:
                self.select_sensitivity_area(selected)
            )
            self.area_buttons[area] = button
            areas.add_widget(button)
        layout.add_widget(areas)

        self.add_sensitivity_slider(layout, "Y sensitivity", "sensitivity_y")
        self.add_sensitivity_slider(layout, "X sensitivity", "sensitivity_x")
        self.add_sensitivity_slider(layout, "Focus zone size", "focus_size",
                                    minimum=10, maximum=100, step=1)
        layout.add_widget(make_label(
            "Adjust the actual in-game values inside the game for changes to take effect.",
            11, MUTED, False, 48
        ))

    def build_ui_settings(self, layout):
        layout.add_widget(make_label("THEME", 14, WHITE, True))
        theme_row = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(6)
        )
        self.theme_buttons = {}
        for theme in ("System", "Light", "Dark"):
            button = ToggleButton(
                text=translate(theme),
                group="app_theme",
                state="down" if self.ui_settings["theme"] == theme else "normal",
                background_normal="",
                background_down="",
                background_color=(
                    BLUE if self.ui_settings["theme"] == theme else CARD
                ),
                color=WHITE,
                font_size=dp(11)
            )
            button.bind(
                on_release=lambda btn, selected=theme:
                self.select_theme(selected)
            )
            self.theme_buttons[theme] = button
            theme_row.add_widget(button)
        layout.add_widget(theme_row)

        layout.add_widget(make_label("ACCENT COLOR", 14, WHITE, True))
        swatches = GridLayout(
            cols=8,
            spacing=dp(4),
            size_hint_y=None,
            height=dp(42)
        )
        for color_hex in (
            "E10600", "FF3B30", "FF9500", "FFCC00",
            "34C759", "0A84FF", "BF5AF2", "64D2FF"
        ):
            swatch = ColorSwatch(
                self.color_from_hex(color_hex),
                lambda color=color_hex: self.select_accent(color),
                selected=(
                    self.ui_settings["accent"].upper() == color_hex
                ),
                size_hint=(None, None),
                size=(dp(34), dp(34))
            )
            swatches.add_widget(swatch)
        layout.add_widget(swatches)

        custom_color = BoxLayout(
            size_hint_y=None,
            height=dp(46),
            spacing=dp(6)
        )
        self.accent_input = TextInput(
            text=self.ui_settings["accent"],
            hint_text="#HEX",
            multiline=False,
            size_hint_y=None,
            height=dp(44),
            background_normal="",
            background_active="",
            background_color=CARD,
            foreground_color=WHITE,
            cursor_color=BLUE
        )
        custom_color.add_widget(self.accent_input)
        custom_color.add_widget(make_button(
            "Apply",
            self.apply_custom_accent,
            BLUE,
            44
        ))
        layout.add_widget(custom_color)

        layout.add_widget(self.make_preference_toggle(
            "Animations",
            "Floating background circles",
            "animations"
        ))
        layout.add_widget(self.make_preference_toggle(
            "Keep screen on",
            "While Arena Panel is open",
            "keep_screen_on"
        ))

        layout.add_widget(make_label(
            "Language (reopen app to apply)",
            13, WHITE, True
        ))
        languages = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(6)
        )
        self.language_buttons = {}
        for language, title in (("en", "English"), ("fa", "Persian")):
            button = ToggleButton(
                text=translate(title),
                group="app_language",
                state=(
                    "down"
                    if self.ui_settings["language"] == language
                    else "normal"
                ),
                background_normal="",
                background_down="",
                background_color=(
                    BLUE
                    if self.ui_settings["language"] == language
                    else CARD
                ),
                color=WHITE,
                font_size=dp(11)
            )
            button.bind(
                on_release=lambda btn, selected=language:
                self.select_language(selected)
            )
            self.language_buttons[language] = button
            languages.add_widget(button)
        layout.add_widget(languages)

    def make_preference_toggle(self, title, description, key):
        row = BoxLayout(
            size_hint_y=None,
            height=dp(58),
            spacing=dp(8)
        )
        text_box = BoxLayout(orientation="vertical")
        text_box.add_widget(make_label(title, 12, WHITE, True, 28))
        text_box.add_widget(make_label(description, 10, MUTED, False, 22))
        row.add_widget(text_box)
        button = ToggleButton(
            text=translate("ON" if self.ui_settings[key] else "OFF"),
            state="down" if self.ui_settings[key] else "normal",
            size_hint=(None, None),
            size=(dp(58), dp(36)),
            background_normal="",
            background_down="",
            background_color=BLUE if self.ui_settings[key] else CARD,
            color=WHITE
        )
        button.bind(
            on_release=lambda toggle, setting=key:
            self.toggle_ui_preference(setting, toggle)
        )
        row.add_widget(button)
        return row

    def add_rotation_setting_spinner(
        self, layout, title, setting, values, label_for
    ):
        row = BoxLayout(
            size_hint_y=None,
            height=dp(44),
            spacing=dp(8),
        )
        row.add_widget(make_label(title, 11, WHITE, True))
        current = self.rotation_settings[setting]
        labels = {
            translate(label_for(value)): value
            for value in values
        }
        spinner = Spinner(
            text=translate(label_for(current)),
            values=tuple(labels),
            size_hint=(None, 1),
            width=dp(150),
            background_normal="",
            background_color=CARD,
            color=WHITE,
            font_size=dp(11),
        )
        spinner.bind(
            text=lambda widget, text, key=setting, options=labels:
            self.set_rotation_setting(key, options[text])
            if text in options else None
        )
        row.add_widget(spinner)
        layout.add_widget(row)

    def set_rotation_setting(self, key, value):
        self.rotation_settings[key] = value
        self.settings_store.put(
            "rotation_settings", **self.rotation_settings
        )
        if self.rotation_overlay_active:
            self.configure_rotation_overlay()

    def on_rotation_overlay_toggle(self, button):
        enabled = button.state == "down"
        button.text = translate(
            "DISABLE HIDDEN EDGE ROTATION"
            if enabled else "ENABLE HIDDEN EDGE ROTATION"
        )
        button.background_color = BLUE if enabled else CARD
        if enabled:
            self.enable_rotation_overlay()
        else:
            self.disable_rotation_overlay()

    def update_rotation_toggle(self, enabled):
        self.rotation_overlay_active = enabled
        if self.rotation_toggle_button is not None:
            self.rotation_toggle_button.state = (
                "down" if enabled else "normal"
            )
            self.rotation_toggle_button.text = translate(
                "DISABLE HIDDEN EDGE ROTATION"
                if enabled else "ENABLE HIDDEN EDGE ROTATION"
            )
            self.rotation_toggle_button.background_color = (
                BLUE if enabled else CARD
            )

    def toggle_ui_preference(self, key, button):
        enabled = button.state == "down"
        button.text = translate("ON" if enabled else "OFF")
        button.background_color = BLUE if enabled else CARD
        if key == "animations":
            self.set_background_animations(enabled)
        elif key == "keep_screen_on":
            self.set_keep_screen_on(enabled)

    def make_setting_toggle(self, title, key):
        row = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )
        row.add_widget(make_label(title, 12, WHITE, True))
        button = ToggleButton(
            text=translate("ON" if self.game_settings[key] else "OFF"),
            state="down" if self.game_settings[key] else "normal",
            size_hint=(None, 1),
            width=dp(68),
            background_normal="",
            background_down="",
            background_color=BLUE if self.game_settings[key] else CARD,
            color=WHITE
        )
        button.bind(
            on_release=lambda btn, setting=key:
            self.toggle_game_setting(setting, btn)
        )
        row.add_widget(button)
        return row

    def add_sensitivity_slider(self, layout, title, key,
                               minimum=0.1, maximum=3.0, step=0.01):
        row = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(68),
            spacing=dp(1)
        )
        value_label = make_label(
            f"{title}: {self.game_settings[key]:.2f}",
            12, WHITE, True, 24
        )
        slider = Slider(
            min=minimum,
            max=maximum,
            step=step,
            value=self.game_settings[key],
            size_hint_y=None,
            height=dp(36)
        )
        slider.bind(
            value=lambda widget, value, setting=key, label=value_label,
            heading=title:
            self.update_sensitivity_value(setting, value, label, heading)
        )
        row.add_widget(value_label)
        row.add_widget(slider)
        layout.add_widget(row)

    def update_sensitivity_value(self, key, value, label, title):
        self.game_settings[key] = value
        label.text = f"{title}: {value:.2f}"
        self.save_game_settings()

    def set_game_setting(self, key, value):
        self.game_settings[key] = value
        self.save_game_settings()

    def toggle_game_setting(self, key, button):
        enabled = button.state == "down"
        button.text = translate("ON" if enabled else "OFF")
        button.background_color = BLUE if enabled else CARD
        self.set_game_setting(key, enabled)

    def select_sensitivity_area(self, area):
        self.game_settings["area"] = area
        for name, button in self.area_buttons.items():
            button.background_color = BLUE if name == area else CARD
        self.save_game_settings()

    def connect_shizuku(self, *args):
        try:
            from jnius import autoclass
            shizuku = autoclass("rikka.shizuku.Shizuku")
            package_manager = autoclass("android.content.pm.PackageManager")
        except ImportError:
            self.shizuku_status_label.text = (
                "Shizuku is available in the Android build only."
            )
            return

        try:
            if not shizuku.pingBinder():
                self.shizuku_status_label.text = (
                    "Shizuku is not running. Start it, then tap Connect again."
                )
                return
            if shizuku.isPreV11():
                self.shizuku_status_label.text = (
                    "Update Shizuku to API v11 or newer."
                )
                return
            if shizuku.checkSelfPermission() != (
                package_manager.PERMISSION_GRANTED
            ):
                shizuku.requestPermission(4107)
                self.shizuku_status_label.text = (
                    "Approve ARENA PANEL in Shizuku, then tap Connect again."
                )
                return

            self.shizuku_bridge = autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            )
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            self.own_package_name = str(activity.getPackageName())
            self.shizuku_bridge.bind(activity)
            self.shizuku_status_label.text = (
                "Shizuku permission granted; connecting to app manager..."
            )
            if self.shizuku_poll_event:
                self.shizuku_poll_event.cancel()
            self.shizuku_poll_elapsed = 0
            self.shizuku_poll_event = Clock.schedule_interval(
                self.poll_shizuku_connection, 0.5
            )
        except Exception as error:
            self.shizuku_status_label.text = (
                f"Shizuku connection failed: {error}"
            )

    def poll_shizuku_connection(self, dt):
        self.shizuku_poll_elapsed += dt
        try:
            if self.shizuku_bridge.isConnected():
                self.shizuku_status_label.text = (
                    "Connected. You can list or stop apps below."
                )
                if self.pending_rotation_overlay:
                    self.open_rotation_overlay()
                    return False
                self.refresh_background_apps()
                return False
        except Exception as error:
            self.shizuku_status_label.text = (
                f"Shizuku connection failed: {error}"
            )
            if self.pending_rotation_overlay:
                self.pending_rotation_overlay = False
                self.update_rotation_toggle(False)
            return False
        if self.shizuku_poll_elapsed >= 15:
            self.shizuku_status_label.text = (
                "Shizuku connection timed out. Check that Shizuku is running."
            )
            if self.pending_rotation_overlay:
                self.pending_rotation_overlay = False
                self.update_rotation_toggle(False)
            return False
        return True

    def refresh_background_apps(self, *args):
        if self.shizuku_bridge is None:
            self.shizuku_status_label.text = (
                "Connect Shizuku before listing apps."
            )
            return
        try:
            if not self.shizuku_bridge.isConnected():
                self.shizuku_status_label.text = (
                    "Shizuku service disconnected. Tap Connect / Refresh."
                )
                return
        except Exception as error:
            self.shizuku_status_label.text = (
                f"Unable to check Shizuku: {error}"
            )
            return

        self.shizuku_status_label.text = "Loading installed apps..."
        threading.Thread(
            target=self.load_background_apps,
            daemon=True
        ).start()

    def load_background_apps(self):
        try:
            packages = self.shizuku_bridge.listUserApps()
            app_names = sorted(
                name.strip()
                for name in str(packages).splitlines()
                if name.strip() and name.strip() != self.own_package_name
            )
            Clock.schedule_once(
                lambda dt: self.display_background_apps(app_names)
            )
        except Exception as error:
            message = str(error)
            Clock.schedule_once(
                lambda dt: self.set_shizuku_error(message)
            )

    def display_background_apps(self, packages):
        self.background_apps_box.clear_widgets()
        if not packages:
            self.background_apps_box.add_widget(make_label(
                "No third-party apps found.",
                11, MUTED, False, 36
            ))
        for package_name in packages:
            row = BoxLayout(
                size_hint_y=None,
                height=dp(45),
                spacing=dp(6)
            )
            row.add_widget(make_label(
                package_name,
                10, WHITE, False, 40
            ))
            row.add_widget(make_button(
                "STOP",
                lambda button, name=package_name:
                self.confirm_stop_background_app(name),
                (0.75, 0.12, 0.20, 1),
                40
            ))
            self.background_apps_box.add_widget(row)
        self.shizuku_status_label.text = (
            f"Connected. {len(packages)} running third-party apps found."
        )

    def confirm_stop_background_app(self, package_name):
        content = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )
        content.add_widget(make_label(
            f"Force-stop {package_name}?",
            13, WHITE, True, 50
        ))
        actions = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8)
        )
        popup = Popup(
            title="Confirm app stop",
            content=content,
            size_hint=(0.9, None),
            height=dp(150),
            auto_dismiss=False
        )

        def stop_confirmed(*_):
            popup.dismiss()
            self.stop_background_app(package_name)

        actions.add_widget(make_button(
            "CANCEL",
            lambda *_: popup.dismiss(),
            CARD,
            42
        ))
        actions.add_widget(make_button(
            "STOP APP",
            stop_confirmed,
            (0.75, 0.12, 0.20, 1),
            42
        ))
        content.add_widget(actions)
        popup.open()

    def stop_background_app(self, package_name):
        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            own_package_name = str(activity.getPackageName())
        except ImportError:
            self.set_shizuku_error(
                "Shizuku app management is available in the Android build only."
            )
            return

        self.shizuku_status_label.text = f"Stopping {package_name}..."
        threading.Thread(
            target=self.run_stop_background_app,
            args=(package_name, own_package_name),
            daemon=True
        ).start()

    def run_stop_background_app(self, package_name, own_package_name):
        try:
            result = self.shizuku_bridge.stopUserApp(
                package_name,
                own_package_name
            )
            Clock.schedule_once(
                lambda dt: self.notify(str(result))
            )
            Clock.schedule_once(
                lambda dt: self.refresh_background_apps(),
                0.1
            )
        except Exception as error:
            message = str(error)
            Clock.schedule_once(
                lambda dt: self.set_shizuku_error(message)
            )

    def set_shizuku_error(self, message):
        self.shizuku_status_label.text = f"Shizuku error: {message}"
        self.notify(f"Shizuku error: {message}")

    def enable_rotation_overlay(self, *args):
        self.pending_rotation_overlay = True
        if self.shizuku_bridge is None:
            self.connect_shizuku()
            return
        try:
            if not self.shizuku_bridge.isConnected():
                self.connect_shizuku()
                return
        except Exception as error:
            self.set_shizuku_error(str(error))
            return
        self.open_rotation_overlay()

    def open_rotation_overlay(self):
        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            bridge = autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            )
            if not bridge.canDrawOverlays(activity):
                bridge.requestOverlayPermission(activity)
                self.pending_rotation_overlay = False
                self.update_rotation_toggle(False)
                self.shizuku_status_label.text = translate(
                    "Allow display over other apps, return here, then enable the hidden area."
                )
                return
            if self.configure_rotation_overlay(activity, bridge):
                self.pending_rotation_overlay = False
                self.update_rotation_toggle(True)
                self.shizuku_status_label.text = translate(
                    "Hidden edge rotation is active."
                )
            else:
                self.pending_rotation_overlay = False
                self.update_rotation_toggle(False)
                self.shizuku_status_label.text = translate(
                    "Could not activate hidden rotation. Check overlay permission."
                )
        except Exception as error:
            self.pending_rotation_overlay = False
            self.update_rotation_toggle(False)
            self.set_shizuku_error(str(error))

    def configure_rotation_overlay(self, activity=None, bridge=None):
        if bridge is None or activity is None:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            bridge = autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            )
        return bridge.showRotationGestureOverlay(
            activity,
            int(self.rotation_settings["horizontal_degrees"]),
            int(self.rotation_settings["vertical_degrees"]),
        )

    def disable_rotation_overlay(self, *args):
        try:
            from jnius import autoclass
            autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            ).hideRotationOverlay()
            self.pending_rotation_overlay = False
            self.update_rotation_toggle(False)
            self.shizuku_status_label.text = translate(
                "Hidden edge rotation is off."
            )
        except Exception as error:
            self.update_rotation_toggle(False)
            self.set_shizuku_error(str(error))

    def save_game_settings(self):
        self.settings_store.put("game_settings", **self.game_settings)

    @staticmethod
    def read_cpu_counters():
        with open("/proc/stat", "r", encoding="utf-8") as cpu_file:
            fields = cpu_file.readline().split()
        if not fields or fields[0] != "cpu":
            raise ValueError("CPU counters are unavailable")
        counters = [int(value) for value in fields[1:]]
        return sum(counters[:8]), counters[3] + (
            counters[4] if len(counters) > 4 else 0
        )

    @staticmethod
    def read_memory_usage():
        memory = {}
        with open("/proc/meminfo", "r", encoding="utf-8") as memory_file:
            for line in memory_file:
                fields = line.split()
                if len(fields) >= 2 and fields[0] in (
                    "MemTotal:", "MemAvailable:"
                ):
                    memory[fields[0]] = int(fields[1])
        total = memory["MemTotal:"]
        available = memory["MemAvailable:"]
        if total <= 0 or available < 0:
            raise ValueError("Memory counters are unavailable")
        return (total - available) * 100 / total

    def update_performance_metrics(self, dt):
        if not self.metric_labels or self.current_tab != "Performance":
            return
        try:
            current_cpu = self.read_cpu_counters()
            if self.cpu_sample is not None:
                total_delta = current_cpu[0] - self.cpu_sample[0]
                idle_delta = current_cpu[1] - self.cpu_sample[1]
                if total_delta > 0:
                    self.metric_labels["cpu"].text = (
                        f"{(total_delta - idle_delta) * 100 / total_delta:.0f}%"
                    )
            self.cpu_sample = current_cpu
        except (OSError, ValueError, IndexError):
            self.metric_labels["cpu"].text = "Unavailable"

        try:
            self.metric_labels["ram"].text = (
                f"{self.read_memory_usage():.0f}%"
            )
        except (OSError, ValueError, KeyError, IndexError):
            self.metric_labels["ram"].text = "Unavailable"

        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            device_bridge = autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            )
            storage_path = str(
                activity.getExternalFilesDir(None).getAbsolutePath()
            )
            storage = shutil.disk_usage(storage_path)
            storage_used = (
                (storage.total - storage.free) * 100 / storage.total
            )
            self.metric_labels["storage"].text = f"{storage_used:.0f}%"

            display_info = str(
                device_bridge.getDisplayInfo(activity)
            ).split("|", 1)
            self.metric_labels["refresh"].text = (
                f"{display_info[1]} Hz"
                if len(display_info) == 2
                else "Unavailable"
            )
            self.device_info_label.text = (
                f"{display_info[0]} | "
                f"{device_bridge.getDeviceInfo()}"
                if len(display_info) == 2
                else str(device_bridge.getDeviceInfo())
            )
            self.metric_labels["battery"].text = str(
                device_bridge.getBatteryInfo(activity)
            )
        except Exception as error:
            for key in ("storage", "refresh", "battery"):
                self.metric_labels[key].text = "Unavailable"
            self.device_info_label.text = (
                f"Device metrics unavailable: {error}"
            )

        self.network_probe_elapsed += dt
        if self.network_probe_elapsed >= 30:
            self.start_network_probe()
            self.network_probe_elapsed = 0

    def start_network_probe(self):
        if self.network_probe_running or self.current_tab != "Performance":
            return
        self.network_probe_running = True
        threading.Thread(
            target=self.measure_network_latency,
            daemon=True
        ).start()

    def measure_network_latency(self):
        try:
            started = time.perf_counter()
            with socket.create_connection(
                ("1.1.1.1", 443),
                timeout=3
            ):
                latency = (time.perf_counter() - started) * 1000
            result = f"{latency:.0f} ms"
        except OSError:
            result = "Unavailable"
        Clock.schedule_once(
            lambda dt: self.set_network_latency(result)
        )

    def set_network_latency(self, result):
        self.network_probe_running = False
        if self.current_tab == "Performance" and "network" in self.metric_labels:
            self.metric_labels["network"].text = result

    def update_touch_test(self, touches, fingers, coverage, move_rate):
        if not hasattr(self, "touch_test_labels"):
            return
        self.touch_test_labels["touches"].text = f"TOUCHES: {touches}"
        self.touch_test_labels["fingers"].text = f"MAX FINGERS: {fingers}"
        self.touch_test_labels["coverage"].text = f"GRID CELLS: {coverage}/16"
        self.touch_test_labels["sampling"].text = (
            f"EVENT RATE: {move_rate:.0f}/s"
        )

    def capture_app_screenshot(self, *args):
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        path = os.path.join(
            self.user_data_dir,
            f"arena-panel-{timestamp}.png"
        )
        try:
            Window.screenshot(name=path)
            Clock.schedule_once(
                lambda dt: self.verify_app_screenshot(path),
                1
            )
        except Exception as error:
            self.notify(f"Screenshot failed: {error}")

    def verify_app_screenshot(self, path):
        if not os.path.isfile(path):
            self.notify("Screenshot was not created.")
            return
        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            device_bridge = autoclass(
                "com.arena.arenapanel.shizuku.ShizukuBridge"
            )
            gallery_uri = str(
                device_bridge.publishScreenshot(activity, path)
            )
            if gallery_uri:
                self.notify("Screenshot saved to Pictures/Arena Panel.")
                return
        except ImportError:
            pass
        except Exception as error:
            self.notify(f"Saved privately; Gallery export failed: {error}")
            return
        self.notify(f"Screenshot saved in app storage:\n{path}")

    def toggle_orientation(self, *args):
        try:
            from jnius import autoclass
            activity = autoclass(
                "org.kivy.android.PythonActivity"
            ).mActivity
            activity_info = autoclass(
                "android.content.pm.ActivityInfo"
            )
            orientation = (
                activity_info.SCREEN_ORIENTATION_LANDSCAPE
                if not self.rotate_landscape
                else activity_info.SCREEN_ORIENTATION_PORTRAIT
            )
            activity.setRequestedOrientation(orientation)
            self.rotate_landscape = not self.rotate_landscape
        except ImportError:
            self.notify("Screen rotation control is available in the Android app.")

    # =================================
    # MODULE SWITCHES
    # =================================

    def toggle_module(self, name, btn):

        state = btn.state == "down"

        self.active[name] = state

        btn.text = translate("ON" if state else "OFF")

        btn.background_color = (
            BLUE if state else
            (0.18, 0.25, 0.38, 1)
        )

        if state:

            self.queue.add(name)

            self.notify(
                name + " added to queue"
            )

        else:

            self.queue.remove(name)

            self.notify(
                name + " inactive"
            )

        self.update_status()

    # =================================
    # SETTINGS
    # =================================

    def set_duration(self, seconds):

        self.queue.duration = seconds

        self.notify(
            f"Countdown: {seconds} seconds"
        )

        self.show_tab("Settings")

    # =================================
    # QUEUE CONTROLS
    # =================================

    def run_queue(self, *args):

        self.queue.start()

    def stop_queue(self, *args):

        self.queue.stop()

    def clear_queue(self, *args):

        self.queue.clear()

        for name in self.active:

            self.active[name] = False

        for name, btn in self.switches.items():

            btn.state = "normal"
            btn.text = translate("OFF")

            btn.background_color = (
                0.18, 0.25, 0.38, 1
            )

        self.update_status()

    # =================================
    # POPUP NOTIFICATIONS
    # =================================

    def notify(self, message):

        popup = Popup(
            title="ARENA PANEL",
            content=make_label(
                message,
                14, WHITE, True, 65
            ),
            size_hint=(0.85, None),
            height=dp(145),
            auto_dismiss=True
        )

        popup.open()

        Clock.schedule_once(
            lambda dt: popup.dismiss(),
            2.2
        )


# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":

    ArenaPanel().run()
