from PyQt6.QtCore import QObject, QTimer, pyqtSignal

class PomodoroTimer(QObject):
    time_updated = pyqtSignal(int)
    phase_finished = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)

        self.phases = {
            "focus": 25 * 60,
            "short_break": 5 * 60,
            "long_break": 30 * 60
        }
        self.current_phase_name = "focus"
        self.remaining_seconds = self.phases[self.current_phase_name]
        self.state = "stopped"
        self.focus_cycles = 0

    def start(self):
        if self.state != "running":
            self.state = "running"
            self.timer.start(1000)

    def pause(self):
        if self.state == "running":
            self.state = "paused"
            self.timer.stop()

    def reset(self):
        self.state = "stopped"
        self.timer.stop()
        self.focus_cycles = 0
        self.current_phase_name = "focus"
        self.remaining_seconds = self.phases[self.current_phase_name]
        self.time_updated.emit(self.remaining_seconds)

    def update_time(self):
        if self.state == "running" and self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.time_updated.emit(self.remaining_seconds)
            if self.remaining_seconds == 0:
                self.finish_phase()

    def finish_phase(self):
        current_phase = self.current_phase_name
        if self.current_phase_name == "focus":
            self.focus_cycles += 1
            if self.focus_cycles % 4 == 0:
                self.current_phase_name = "long_break"
            else:
                self.current_phase_name = "short_break"
        else:
            self.current_phase_name = "focus"

        next_phase = self.current_phase_name
        self.remaining_seconds = self.phases[self.current_phase_name]
        self.time_updated.emit(self.remaining_seconds)
        self.phase_finished.emit(current_phase, next_phase)
        # Automatically start the next phase
        self.start()
