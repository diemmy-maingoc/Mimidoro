from database import Database
from tkinter import simpledialog

import customtkinter as ctk
from tkinter import messagebox

from timer import PomodoroTimer
from translations import TRANSLATIONS
from settings import load_settings, save_settings

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from pathlib import Path
from PIL import Image


import tkinter as tk

# Application colors
LIGHT_BG = "#FFF8F2"
DARK_BG = "#24212B"

TOMATO_COLOR = "#E76F68"
CAT_COLOR = "#D9A77B"

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "assets" / "images"


class MimidoroApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        # Application settings
        self.settings = load_settings()

        self.language = self.settings["language"]
        self.appearance = self.settings["appearance"]

        ctk.set_appearance_mode(self.appearance)
        ctk.set_default_color_theme("blue")

        # Window
        self.title("Mimidoro")
        self.geometry("420x520")
        self.minsize(380, 480)

        # Timer engine
        self.timer = PomodoroTimer(
            work_minutes=self.settings["work_minutes"],
            short_break_minutes=self.settings["short_break_minutes"],
            long_break_minutes=self.settings["long_break_minutes"],
            long_break_interval=self.settings["long_break_interval"]
        )

        # Update callback
        self.update_id = None

        # Database
        self.db = Database()

        # Currently selected task
        self.active_task_id = None

        # Load character assets
        self.load_characters()

        # Build interface
        self.create_widgets()

        self.update_task_entry_theme()

        # Initial display
        self.refresh_ui()

        # Handle window closing
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Start interface update loop
        self.update_clock()

    def t(self, key):
        """Get translated text."""
        return TRANSLATIONS[self.language][key]

    def create_widgets(self):

        # Main container
        self.main_frame = ctk.CTkFrame(
            self,
            corner_radius=20
        )
        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        # App title
        self.title_label = ctk.CTkLabel(
            self.main_frame,
            text="Mimidoro",
            font=ctk.CTkFont(
                size=26,
                weight="bold"
            )
        )
        self.title_label.pack(pady=(15, 10))

        # Tabs
        self.tabs = ctk.CTkTabview(
            self.main_frame,
            width=350,
            height=380
        )
        self.tabs.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=5
        )

        self.tabs.add("Timer")
        self.tabs.add("Tasks")
        self.tabs.add("Statistics")
        self.tabs.add("Settings")

        self.create_timer_tab()
        self.create_tasks_tab()
        self.create_stats_tab()
        self.create_settings_tab()

    def create_timer_tab(self):

        tab = self.tabs.tab("Timer")

        # Character
        self.character_label = ctk.CTkLabel(
            tab,
            text="",
            image=self.tomato_image
        )
        self.character_label.pack(pady=(10, 0))

        # Session name
        self.mode_label = ctk.CTkLabel(
            tab,
            text="",
            font=ctk.CTkFont(
                size=20,
                weight="bold"
            )
        )
        self.mode_label.pack(pady=5)

        # Timer
        self.timer_label = ctk.CTkLabel(
            tab,
            text="25:00",
            font=ctk.CTkFont(
                size=52,
                weight="bold"
            )
        )
        self.timer_label.pack(pady=5)

        # Motivational message
        self.message_label = ctk.CTkLabel(
            tab,
            text="",
            font=ctk.CTkFont(size=13)
        )
        self.message_label.pack(pady=5)

        # Button container
        self.button_frame = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        self.button_frame.pack(pady=10)

        # Start / Pause button
        self.start_button = ctk.CTkButton(
            self.button_frame,
            text="Start",
            width=110,
            fg_color=TOMATO_COLOR,
            hover_color="#D85C55",
            command=self.toggle_timer
        )
        self.start_button.pack(
            side="left",
            padx=5
        )

        # Reset button
        self.reset_button = ctk.CTkButton(
            self.button_frame,
            text="Reset",
            width=90,
            fg_color="#A8A0A0",
            hover_color="#817979",
            command=self.reset_timer
        )
        self.reset_button.pack(
            side="left",
            padx=5
        )

        # Completed sessions
        self.completed_label = ctk.CTkLabel(
            tab,
            text=""
        )
        self.completed_label.pack(pady=5)

    def create_tasks_tab(self):

        tab = self.tabs.tab("Tasks")

        # Title
        self.tasks_title = ctk.CTkLabel(
            tab,
            text="My Tasks",
            font=ctk.CTkFont(
                size=20,
                weight="bold"
            )
        )
        self.tasks_title.pack(pady=(10, 15))

        # Input frame
        input_frame = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        input_frame.pack(
            fill="x",
            padx=10
        )

        # Task entry
        self.task_entry = tk.Entry(
            input_frame,
            font=("Arial", 14),
            bg="#FFF8F2",
            fg="#574B48",
            insertbackground="#574B48",
            relief="flat",
            highlightthickness=1,
            highlightbackground="#EFA5A5",
            highlightcolor="#E76F68"
        )

        self.task_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 5),
            ipady=8
        )

        self.task_entry.bind(
            "<Return>",
            lambda event: self.add_task()
        )

        # Add button
        self.add_task_button = ctk.CTkButton(
            input_frame,
            text="+",
            width=40,
            fg_color=TOMATO_COLOR,
            command=self.add_task
        )
        self.add_task_button.pack(side="right")

        # Scrollable task list
        self.task_list_frame = ctk.CTkScrollableFrame(
            tab,
            height=220
        )
        self.task_list_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=15
        )

        # Load saved tasks
        self.refresh_tasks()

    def create_stats_tab(self):

        tab = self.tabs.tab("Statistics")

        self.stats_frame = ctk.CTkScrollableFrame(
            tab,
            fg_color="transparent"
        )
        self.stats_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.stats_title = ctk.CTkLabel(
            self.stats_frame,
            text="My Progress",
            font=ctk.CTkFont(
                size=22,
                weight="bold"
            )
        )
        self.stats_title.pack(pady=(10, 20))

        self.focus_stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=18)
        )
        self.focus_stats_label.pack(pady=10)

        self.session_stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=18)
        )
        self.session_stats_label.pack(pady=10)

        self.task_stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=18)
        )
        self.task_stats_label.pack(pady=10)

        # Monthly statistics section
        self.monthly_title = ctk.CTkLabel(
            self.stats_frame,
            text="This Month",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.monthly_title.pack(pady=(20, 10))

        self.monthly_focus_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=15)
        )
        self.monthly_focus_label.pack(pady=5)

        self.monthly_sessions_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=15)
        )
        self.monthly_sessions_label.pack(pady=5)

        # Study streak section
        self.current_streak_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=15)
        )
        self.current_streak_label.pack(pady=(15, 5))

        self.longest_streak_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=15)
        )
        self.longest_streak_label.pack(pady=5)

        # Weekly chart title
        self.weekly_title = ctk.CTkLabel(
            self.stats_frame,
            text="Focus Time - Last 7 Days",
            font=ctk.CTkFont(
                size=16,
                weight="bold"
            )
        )
        self.weekly_title.pack(pady=(20, 10))

        # Chart container
        self.chart_frame = ctk.CTkFrame(
            self.stats_frame,
            corner_radius=12
        )
        self.chart_frame.pack(
            fill="x",
            padx=5,
            pady=(0, 15)
        )

        # Matplotlib objects
        self.chart_figure = None
        self.chart_canvas = None

        # Initial statistics
        self.refresh_stats()

    def create_settings_tab(self):

        tab = self.tabs.tab("Settings")

        # Scrollable container
        self.settings_frame = ctk.CTkScrollableFrame(
            tab,
            fg_color="transparent"
        )
        self.settings_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # Timer settings title
        self.duration_title = ctk.CTkLabel(
            self.settings_frame,
            text="Timer Settings",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.duration_title.pack(pady=(5, 10))

        # Focus duration
        self.work_label = ctk.CTkLabel(
            self.settings_frame,
            text="Focus (minutes)"
        )
        self.work_label.pack()

        self.work_entry = ctk.CTkEntry(
            self.settings_frame,
            width=150,
            justify="center"
        )
        self.work_entry.pack(pady=(0, 10))
        self.work_entry.insert(
            0,
            str(self.settings["work_minutes"])
        )

        # Short break duration
        self.short_label = ctk.CTkLabel(
            self.settings_frame,
            text="Short Break (minutes)"
        )
        self.short_label.pack()

        self.short_entry = ctk.CTkEntry(
            self.settings_frame,
            width=150,
            justify="center"
        )
        self.short_entry.pack(pady=(0, 10))
        self.short_entry.insert(
            0,
            str(self.settings["short_break_minutes"])
        )

        # Long break duration
        self.long_label = ctk.CTkLabel(
            self.settings_frame,
            text="Long Break (minutes)"
        )
        self.long_label.pack()

        self.long_entry = ctk.CTkEntry(
            self.settings_frame,
            width=150,
            justify="center"
        )
        self.long_entry.pack(pady=(0, 10))
        self.long_entry.insert(
            0,
            str(self.settings["long_break_minutes"])
        )

        # Long break interval
        self.interval_label = ctk.CTkLabel(
            self.settings_frame,
            text="Long Break After (sessions)"
        )
        self.interval_label.pack()

        self.interval_entry = ctk.CTkEntry(
            self.settings_frame,
            width=150,
            justify="center"
        )
        self.interval_entry.pack(pady=(0, 15))
        self.interval_entry.insert(
            0,
            str(self.settings["long_break_interval"])
        )

        # Save button
        self.save_button = ctk.CTkButton(
            self.settings_frame,
            text="Save Settings",
            command=self.save_timer_settings,
            fg_color=TOMATO_COLOR
        )
        self.save_button.pack(pady=10)

        # Appearance
        self.theme_label = ctk.CTkLabel(
            self.settings_frame,
            text="Appearance"
        )
        self.theme_label.pack(pady=(15, 5))

        self.theme_switch = ctk.CTkSwitch(
            self.settings_frame,
            text="Dark Mode",
            command=self.toggle_theme
        )
        self.theme_switch.pack(pady=5)

        if self.appearance == "Dark":
            self.theme_switch.select()
        else:
            self.theme_switch.deselect()

        # Language
        self.language_label = ctk.CTkLabel(
            self.settings_frame,
            text="Language"
        )
        self.language_label.pack(pady=(15, 5))

        self.language_menu = ctk.CTkOptionMenu(
            self.settings_frame,
            values=["English", "Tiếng Việt"],
            command=self.change_language
        )
        self.language_menu.pack(pady=5)

        if self.language == "vi":
            self.language_menu.set("Tiếng Việt")
        else:
            self.language_menu.set("English")

    def toggle_timer(self):

        if self.timer.is_running:
            self.timer.pause()
        else:
            self.timer.start()

        self.refresh_ui()

    def reset_timer(self):

        self.timer.reset()
        self.refresh_ui()

    def update_clock(self):

        # Check session completion
        if self.timer.is_finished():

            previous_mode = self.timer.mode

            if previous_mode == "focus":

                # Save completed focus session
                self.db.add_focus_session(
                    task_id=self.active_task_id,
                    duration_seconds=self.timer.work_duration
                )

                # Update selected task
                if self.active_task_id is not None:
                    self.db.add_pomodoro(self.active_task_id)
                    self.refresh_tasks()

            self.timer.next_session()

            if previous_mode == "focus":
                self.refresh_stats()

            if previous_mode == "focus":
                messagebox.showinfo(
                    "Mimidoro",
                    self.t("focus_finished")
                )
            else:
                messagebox.showinfo(
                    "Mimidoro",
                    self.t("break_finished")
                )

        self.refresh_ui()

        # Schedule next UI update
        self.update_id = self.after(
            200,
            self.update_clock
        )

    def refresh_ui(self):

        # Update timer
        self.timer_label.configure(
            text=self.timer.get_display_time()
        )

        # Update character and session
        if self.timer.mode == "focus":

            if self.tomato_image is not None:
                self.character_label.configure(
                    image=self.tomato_image,
                    text=""
                )
            else:
                self.character_label.configure(
                    image=None,
                    text="🍅"
                )

            self.mode_label.configure(
                text=self.t("focus"),
                text_color=TOMATO_COLOR
            )

            self.message_label.configure(
                text=self.t("focus_message")
            )

        else:

            if self.cat_image is not None:
                self.character_label.configure(
                    image=self.cat_image,
                    text=""
                )
            else:
                self.character_label.configure(
                    image=None,
                    text="🐱"
                )

            mode_key = (
                "short_break"
                if self.timer.mode == "short_break"
                else "long_break"
            )

            self.mode_label.configure(
                text=self.t(mode_key),
                text_color=CAT_COLOR
            )

            self.message_label.configure(
                text=self.t("break_message")
            )

        # Update start/pause button
        if self.timer.is_running:

            button_text = self.t("pause")

        elif self.timer.get_remaining_time() < (
            self.timer.work_duration
            if self.timer.mode == "focus"
            else (
                self.timer.short_break_duration
                if self.timer.mode == "short_break"
                else self.timer.long_break_duration
            )
        ):

            button_text = self.t("resume")

        else:
            button_text = self.t("start")

        self.start_button.configure(
            text=button_text
        )

        self.reset_button.configure(
            text=self.t("reset")
        )

        self.completed_label.configure(
            text=(
                f"{self.t('completed')}: "
                f"{self.timer.pomodoros_completed}"
            )
        )

        self.theme_label.configure(
            text=self.t("theme")
        )

        self.language_label.configure(
            text=self.t("language")
        )

        self.duration_title.configure(
            text=self.t("timer_settings")
        )

        self.work_label.configure(
            text=self.t("work_minutes")
        )

        self.short_label.configure(
            text=self.t("short_minutes")
        )

        self.long_label.configure(
            text=self.t("long_minutes")
        )

        self.interval_label.configure(
            text=self.t("break_interval")
        )

        self.save_button.configure(
            text=self.t("save_settings")
        )

        self.theme_switch.configure(
            text=self.t("dark_mode")
        )

        self.tasks_title.configure(
            text=self.t("my_tasks")
        )

        """self.task_entry.configure(
            placeholder_text=self.t("task_placeholder")
        )"""

        self.stats_title.configure(
            text=self.t("my_progress")
        )

        self.weekly_title.configure(
            text=self.t("weekly_focus")
        )

    def toggle_theme(self):

        if self.theme_switch.get() == 1:
            self.appearance = "Dark"
        else:
            self.appearance = "Light"

        ctk.set_appearance_mode(self.appearance)

        self.update_task_entry_theme()
        self.refresh_weekly_chart()

        self.settings["appearance"] = self.appearance

        try:
            save_settings(self.settings)
        except OSError as error:
            messagebox.showerror(
                "Save Error",
                f"Could not save appearance:\n{error}"
            )

    def change_language(self, choice):

        if choice == "Tiếng Việt":
            self.language = "vi"
        else:
            self.language = "en"

        self.settings["language"] = self.language

        try:
            save_settings(self.settings)
        except OSError as error:
            messagebox.showerror(
                "Save Error",
                f"Could not save language:\n{error}"
            )

        self.refresh_ui()
        self.refresh_stats()

    def on_close(self):

        if self.update_id is not None:
            self.after_cancel(self.update_id)

        self.destroy()

    def save_timer_settings(self):

        try:
            work = int(self.work_entry.get())
            short_break = int(self.short_entry.get())
            long_break = int(self.long_entry.get())
            interval = int(self.interval_entry.get())

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Please enter valid whole numbers."
            )
            return

        values = [work, short_break, long_break, interval]

        if not all(1 <= value <= 999 for value in values):
            messagebox.showerror(
                "Invalid Input",
                "Values must be between 1 and 999."
            )
            return

        # Update settings
        self.settings["work_minutes"] = work
        self.settings["short_break_minutes"] = short_break
        self.settings["long_break_minutes"] = long_break
        self.settings["long_break_interval"] = interval

        try:
            save_settings(self.settings)

        except OSError as error:
            messagebox.showerror(
                "Save Error",
                f"Could not save settings:\n{error}"
            )
            return

        # Update timer
        self.timer.update_settings(
            work_minutes=work,
            short_break_minutes=short_break,
            long_break_minutes=long_break,
            long_break_interval=interval
        )

        self.refresh_ui()

        messagebox.showinfo(
            "Mimidoro",
            "Settings saved successfully!"
        )

    def add_task(self):

        title = self.task_entry.get().strip()

        if not title:
            return

        self.db.add_task(title)

        self.task_entry.delete(0, "end")

        self.refresh_tasks()

    def refresh_tasks(self):

        # Clear previous task widgets
        for widget in self.task_list_frame.winfo_children():
            widget.destroy()

        tasks = self.db.get_tasks()

        for task in tasks:

            task_id = task["id"]
            title = task["title"]
            completed = bool(task["completed"])
            pomodoros = task["pomodoros"]

            # Shorten long task titles
            display_title = (
                title if len(title) <= 30
                else title[:27] + "..."
            )

            # Main task container
            task_frame = ctk.CTkFrame(
                self.task_list_frame,
                corner_radius=12
            )
            task_frame.pack(
                fill="x",
                padx=5,
                pady=5
            )

            # Row 1: Task name and checkbox
            checkbox = ctk.CTkCheckBox(
                task_frame,
                text=display_title,
                command=lambda tid=task_id: self.toggle_task(tid)
            )
            checkbox.pack(
                anchor="w",
                padx=12,
                pady=(10, 5)
            )

            if completed:
                checkbox.select()

            # Row 2: Pomodoro count and actions
            action_frame = ctk.CTkFrame(
                task_frame,
                fg_color="transparent"
            )
            action_frame.pack(
                fill="x",
                padx=12,
                pady=(0, 10)
            )

            # Pomodoro count
            count_label = ctk.CTkLabel(
                action_frame,
                text=f"🍅 {pomodoros}",
                font=ctk.CTkFont(size=13)
            )
            count_label.pack(
                side="left",
                padx=(0, 10)
            )

            # Select task button
            select_button = ctk.CTkButton(
                action_frame,
                text="▶",
                width=40,
                fg_color="#7BAE9E",
                hover_color="#629586",
                command=lambda tid=task_id: self.select_task(tid)
            )
            select_button.pack(
                side="left",
                padx=3
            )

            # Edit task button
            edit_button = ctk.CTkButton(
                action_frame,
                text="✎",
                width=40,
                fg_color="#E7B96A",
                hover_color="#D4A554",
                command=lambda tid=task_id, t=title: self.edit_task(tid, t)
            )
            edit_button.pack(
                side="left",
                padx=3
            )

            # Delete task button
            delete_button = ctk.CTkButton(
                action_frame,
                text="×",
                width=40,
                fg_color="#D97979",
                hover_color="#BF5D5D",
                command=lambda tid=task_id: self.delete_task(tid)
            )
            delete_button.pack(
                side="right",
                padx=3
            )

    def toggle_task(self, task_id):

        tasks = self.db.get_tasks()

        for task in tasks:
            if task["id"] == task_id:

                new_status = not bool(task["completed"])

                self.db.complete_task(task_id, new_status)

                if new_status and self.active_task_id == task_id:
                    self.active_task_id = None

                break

        self.refresh_tasks()

        self.refresh_stats()

    def edit_task(self, task_id, current_title):

        new_title = simpledialog.askstring(
            self.t("edit_task"),
            self.t("task_placeholder"),
            initialvalue=current_title,
            parent=self
        )

        if new_title is None:
            return

        new_title = new_title.strip()

        if not new_title:
            return

        self.db.update_task(task_id, new_title)

        self.refresh_tasks()

    def delete_task(self, task_id):

        confirm = messagebox.askyesno(
            self.t("delete_task"),
            self.t("confirm_delete"),
            parent=self
        )

        if not confirm:
            return

        self.db.delete_task(task_id)

        if self.active_task_id == task_id:
            self.active_task_id = None

        self.refresh_tasks()

    def select_task(self, task_id):

        tasks = self.db.get_tasks()

        for task in tasks:

            if task["id"] == task_id:

                if task["completed"]:
                    return

                self.active_task_id = task_id

                self.refresh_tasks()
                return

    def update_task_entry_theme(self):

        if self.appearance == "Dark":
            self.task_entry.configure(
                bg="#342F3B",
                fg="#F8EDE7",
                insertbackground="#F8EDE7",
                highlightbackground="#806B83",
                highlightcolor="#E6A0AC"
            )

        else:
            self.task_entry.configure(
                bg="#FFF8F2",
                fg="#574B48",
                insertbackground="#574B48",
                highlightbackground="#EFA5A5",
                highlightcolor="#E76F68"
            )

    def refresh_stats(self):

        today = self.db.get_today_stats()

        completed_tasks = self.db.get_completed_tasks_count()

        hours, remainder = divmod(today["seconds"], 3600)
        minutes = remainder // 60

        self.focus_stats_label.configure(
            text=f"🍅 {self.t('today_focus')}: {hours}h {minutes}m"
        )

        self.session_stats_label.configure(
            text=f"⏱️ {self.t('today_pomodoros')}: {today['sessions']}"
        )

        self.task_stats_label.configure(
            text=f"✅ {self.t('tasks_completed')}: {completed_tasks}"
        )

        # Monthly statistics
        monthly = self.db.get_monthly_stats()

        monthly_hours, monthly_remainder = divmod(
            monthly["seconds"], 3600
        )
        monthly_minutes = monthly_remainder // 60

        self.monthly_title.configure(
            text=self.t("monthly_stats")
        )

        self.monthly_focus_label.configure(
            text=(
                f"🍅 {self.t('monthly_focus')}: "
                f"{monthly_hours}h {monthly_minutes}m"
            )
        )

        self.monthly_sessions_label.configure(
            text=(
                f"⏱️ {self.t('monthly_sessions')}: "
                f"{monthly['sessions']}"
            )
        )

        # Study streak
        streak = self.db.get_study_streak()

        self.current_streak_label.configure(
            text=(
                f"🔥 {self.t('current_streak')}: "
                f"{streak['current']} {self.t('days')}"
            )
        )

        self.longest_streak_label.configure(
            text=(
                f"🏆 {self.t('longest_streak')}: "
                f"{streak['longest']} {self.t('days')}"
            )
        )

        self.refresh_weekly_chart()

    def refresh_weekly_chart(self):

        # Get weekly data
        weekly_data = self.db.get_weekly_stats()

        dates = [
            item["date"][5:]
            for item in weekly_data
        ]

        minutes = [
            item["minutes"]
            for item in weekly_data
        ]

        # Colors for Light/Dark Mode
        if self.appearance == "Dark":
            background = "#342F3B"
            text_color = "#F8EDE7"
            grid_color = "#625A68"
        else:
            background = "#FFF8F2"
            text_color = "#574B48"
            grid_color = "#E7D8D1"

        # Remove previous chart
        if self.chart_canvas is not None:
            self.chart_canvas.get_tk_widget().destroy()

        if self.chart_figure is not None:
            self.chart_figure.clear()

        # Create figure
        self.chart_figure = Figure(
            figsize=(4, 2.5),
            dpi=100,
            facecolor=background
        )

        ax = self.chart_figure.add_subplot(111)

        ax.set_facecolor(background)

        # Draw bars
        ax.bar(
            dates,
            minutes,
            color=TOMATO_COLOR,
            width=0.6
        )

        # Axis styling
        ax.tick_params(
            axis="both",
            colors=text_color,
            labelsize=8
        )
        ax.tick_params(axis="x", labelrotation=35)

        ax.set_ylabel(
            self.t("focus_minutes"),
            color=text_color,
            fontsize=9
        )

        ax.grid(
            axis="y",
            color=grid_color,
            alpha=0.5
        )

        ax.set_axisbelow(True)

        # Hide borders
        for spine in ax.spines.values():
            spine.set_visible(False)

        # Show empty state
        if not any(minutes):
            ax.text(
                0.5,
                0.5,
                self.t("no_focus_data"),
                ha="center",
                va="center",
                transform=ax.transAxes,
                color=text_color,
                fontsize=10
            )

        # Adjust layout
        self.chart_figure.tight_layout()

        # Embed chart
        self.chart_canvas = FigureCanvasTkAgg(
            self.chart_figure,
            master=self.chart_frame
        )

        self.chart_canvas.draw()

        self.chart_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

    def load_characters(self):
        """Load Mimidoro character images."""

        tomato_path = IMAGE_DIR / "tomato.png"
        cat_path = IMAGE_DIR / "cat.png"

        self.tomato_image = None
        self.cat_image = None

        if tomato_path.exists():
            tomato = Image.open(tomato_path).convert("RGBA")

            self.tomato_image = ctk.CTkImage(
                light_image=tomato,
                dark_image=tomato,
                size=(120, 120)
            )

        if cat_path.exists():
            cat = Image.open(cat_path).convert("RGBA")

            self.cat_image = ctk.CTkImage(
                light_image=cat,
                dark_image=cat,
                size=(120, 120)
            )
if __name__ == "__main__":
    app = MimidoroApp()
    app.mainloop()