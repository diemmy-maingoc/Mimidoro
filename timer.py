import time

class PomodoroTimer:
    def __init__(
            self,
            work_minutes=25,
            short_break_minutes=5,
            long_break_minutes=15,
            long_break_interval=4,

    ):
        # Timer setting
        self.work_duration = work_minutes * 60
        self.short_break_duration = short_break_minutes * 60
        self.long_break_duration = long_break_minutes * 60
        self.long_break_interval = long_break_interval

        # Timer state
        self.mode = "focus"
        self.remaining_seconds = self.work_duration

        self.is_running = False
        self.end_time = None

        # Statistics
        self.pomodoros_completed = 0

    def start(self):
        """Start or resume the timer."""

        if self.is_running:
            return

        self.is_running = True
        self.end_time = time.monotonic() + self.remaining_seconds

    def pause(self):
        """Pause the timer."""
        if not self.is_running:
            return

        self.remaining_seconds = self.get_remaining_time()

        self.is_running = False
        self.end_time = None

    def reset(self):
        """Reset the current session."""

        self.is_running = False
        self.end_time = None

        if self.mode == "focus":
            self.remaining_seconds = self.work_duration

        elif self.mode == "short_break":
            self.remaining_seconds = self.short_break_duration

        else:
            self.remaining_seconds = self.long_break_duration

    def get_remaining_time(self):
        """Return remaining seconds."""

        if not self.is_running:
            return self.remaining_seconds

        remaining = self.end_time - time.monotonic()

        return max(0, remaining)

    def get_display_time(self):
        """Return formatted time."""

        remaining = self.get_remaining_time()

        # Round up to avoid skipping the initial second
        import math
        remaining = math.ceil(remaining)

        minutes, seconds = divmod(remaining, 60)

        return f"{minutes:02d}:{seconds:02d}"

    def is_finished(self):
        """Check whether the session has finished."""

        return (
                self.is_running
                and self.get_remaining_time() <= 0
        )

    def next_session(self):
        """Switch between focus and break sessions."""

        self.is_running = False
        self.end_time = None

        if self.mode == "focus":

            self.pomodoros_completed += 1

            if (
                    self.pomodoros_completed
                    % self.long_break_interval == 0
            ):
                self.mode = "long_break"
                self.remaining_seconds = self.long_break_duration

            else:
                self.mode = "short_break"
                self.remaining_seconds = self.short_break_duration

        else:
            self.mode = "focus"
            self.remaining_seconds = self.work_duration

    def update_settings(
            self,
            work_minutes,
            short_break_minutes,
            long_break_minutes,
            long_break_interval
    ):
        """Update timer durations."""

        self.work_duration = work_minutes * 60
        self.short_break_duration = short_break_minutes * 60
        self.long_break_duration = long_break_minutes * 60
        self.long_break_interval = long_break_interval

        # Reset current session with new duration
        self.reset()
