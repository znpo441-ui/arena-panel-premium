
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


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

def make_label(text, size=14, color=WHITE,
               bold=False, height=35):

    return Label(
        text=text,
        font_size=dp(size),
        color=color,
        bold=bold,
        size_hint_y=None,
        height=dp(height),
        halign="left",
        valign="middle"
    )


def make_button(text, callback=None,
                color=BLUE, height=45):

    btn = Button(
        text=text,
        size_hint_y=None,
        height=dp(height),
        background_normal="",
        background_down="",
        background_color=color,
        color=WHITE,
        bold=True,
        font_size=dp(13)
    )

    if callback:
        btn.bind(on_release=callback)

    return btn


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

        self.main = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(9)
        )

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
            size_hint_y=None,
            height=dp(45),
            spacing=dp(6)
        )

        for tab in ["Aim", "Misc", "Settings"]:

            tabs.add_widget(
                make_button(
                    tab,
                    lambda btn, t=tab: self.show_tab(t),
                    BLUE if tab == "Aim" else CARD
                )
            )

        self.main.add_widget(tabs)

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

        return self.main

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

    # =================================
    # TAB SYSTEM
    # =================================

    def show_tab(self, tab):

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
                    text="ON" if self.active[name] else "OFF",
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

        scroll.add_widget(layout)

        self.content.add_widget(scroll)

    # =================================
    # MODULE SWITCHES
    # =================================

    def toggle_module(self, name, btn):

        state = btn.state == "down"

        self.active[name] = state

        btn.text = "ON" if state else "OFF"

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
            btn.text = "OFF"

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
