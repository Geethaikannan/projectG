import psutil
import win32gui
import win32process
import time

class ActiveAppTracker:
    def __init__(self):
        self.current_app = ""
        self.start_time = time.time()

    def get_active_process_name(self):
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            return process.name().lower()
        except:
            return ""

    def track_app_usage(self):
        new_app = self.get_active_process_name()
        if new_app != self.current_app:
            elapsed = time.time() - self.start_time
            self.current_app = new_app
            self.start_time = time.time()
            return self.current_app, elapsed
        return self.current_app, 0

class WindowTitleCapture:
    def __init__(self):
        self.current_title = ""

    def get_window_title(self):
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return title
        except:
            return ""

    def capture_title_change(self):
        new_title = self.get_window_title()
        if new_title != self.current_title:
            self.current_title = new_title
            return new_title
        return None

class ActivityMonitor:
    def __init__(self):
        self.app_tracker = ActiveAppTracker()
        self.title_capture = WindowTitleCapture()
        self.usage_data = {}

    def monitor_activity(self):
        app, usage_time = self.app_tracker.track_app_usage()
        title = self.title_capture.capture_title_change()

        if app not in self.usage_data:
            self.usage_data[app] = 0
        self.usage_data[app] += usage_time

        return {
            'active_app': app,
            'usage_time': self.usage_data[app],
            'window_title': title
        }
