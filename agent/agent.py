import time
import threading
from core.activity_monitor import ActivityMonitor
from core.keyword_detection import KeywordDetectionEngine
from core.risk_scoring import RiskScoringEngine
from core.api_communication import APICommunicationModule

BACKEND_URL = "http://localhost:8000"
DEVICE_ID = "PC102"  # Unique device identifier
API_TOKEN = "your-api-token"  # Obtained from backend registration

# Blacklisted applications
BLACKLISTED_APPS = ["cmd.exe", "powershell.exe", "regedit.exe"]

class AgentCore:
    def __init__(self):
        self.activity_monitor = ActivityMonitor()
        self.keyword_engine = KeywordDetectionEngine()
        self.risk_engine = RiskScoringEngine()
        self.api_module = APICommunicationModule(DEVICE_ID, BACKEND_URL, API_TOKEN)
        self.running = True
        self.blacklisted_app_time = 0
        self.pattern_anomalies = 0

    def monitor_activity(self):
        while self.running:
            activity_data = self.activity_monitor.monitor_activity()
            active_app = activity_data['active_app']
            window_title = activity_data['window_title']
            usage_time = activity_data['usage_time']

            # Detect keywords in window title
            if window_title:
                keyword_count = self.keyword_engine.detect_and_count(window_title)

            # Track blacklisted app usage
            if active_app in BLACKLISTED_APPS:
                self.blacklisted_app_time += usage_time

            # Simple pattern anomaly detection (placeholder)
            # In a real implementation, this would track more complex patterns
            self.pattern_anomalies += 0  # Placeholder

            time.sleep(1)  # Monitor every second

    def periodic_send(self):
        while self.running:
            time.sleep(30)  # Send every 30 seconds

            # Calculate risk score
            keyword_count = self.keyword_engine.get_suspicious_keyword_count()
            risk_score = self.risk_engine.compute_risk_score(
                keyword_count,
                self.blacklisted_app_time / 60,  # Convert to minutes
                self.pattern_anomalies
            )

            # Send data to backend
            status, response = self.api_module.send_activity_data(
                risk_score,
                keyword_count,
                self.activity_monitor.app_tracker.current_app,
                self.activity_monitor.usage_data.get(self.activity_monitor.app_tracker.current_app, 0)
            )

            if status == 200:
                print(f"Data sent successfully: Risk Score {risk_score}")
            else:
                print(f"Failed to send data: {status} - {response}")

            # Reset counters
            self.keyword_engine.reset_detection()
            self.blacklisted_app_time = 0
            self.pattern_anomalies = 0

    def run(self):
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self.monitor_activity)
        monitor_thread.daemon = True
        monitor_thread.start()

        # Start periodic send thread
        send_thread = threading.Thread(target=self.periodic_send)
        send_thread.daemon = True
        send_thread.start()

        print("SentinelDesk Agent Core started. Monitoring activity...")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.running = False
            print("Agent stopped.")

if __name__ == "__main__":
    agent = AgentCore()
    agent.run()
