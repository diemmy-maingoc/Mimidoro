import time
from timer import PomodoroTimer

timer = PomodoroTimer(
    work_minutes=1,
    short_break_minutes=1,
    long_break_minutes=2
)

print("Starting Mimidoro Timer!")

timer.start()

while not timer.is_finished():
    print(
        timer.get_display_time(),
        end="\r"
    )
    time.sleep(0.1)

timer.next_session()

print("\nFocus session completed!")
print("Next mode:", timer.mode)
print("Completed Pomodoros:", timer.pomodoros_completed)