import json
import os
from datetime import datetime

class AuditLogger:
    def __init__(self, log_name="pipeline_log"):
        self.log_name = log_name  # Ensure this is saved!
        self.session_start = datetime.now().isoformat()
        
        # Define paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        self.log_dir = os.path.join(project_root, "logs", "audit")
        os.makedirs(self.log_dir, exist_ok=True)
        
        self.log_file = os.path.join(self.log_dir, f"{log_name}.json")
        
        # Initial data structure
        self.audit_data = {
            "session_id": log_name,
            "session_start": self.session_start,
            "events": []
        }

    def log_event(self, agent, event_type, status, metadata=None):
        event = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent,
            "event": event_type,
            "status": status,
            "metadata": metadata or {}
        }
        self.audit_data["events"].append(event)
        self.save_log()
        print(f"[*] [LOG] {agent}: {event_type} -> {status}")

    def save_log(self):
        with open(self.log_file, "w") as f:
            json.dump(self.audit_data, f, indent=4)

    def generate_pipeline_summary(self, final_outcome):
        """Generates the high-level summary file for metrics."""
        summary = {
            "run_id": self.log_name, # This will work now!
            "outcome": final_outcome,
            "total_steps": len(self.audit_data["events"]),
            "timestamp": datetime.now().isoformat()
        }
        summary_path = self.log_file.replace(".json", "_summary.json")
        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=4)
        print(f"[*] [SUMMARY] Pipeline report generated: {summary_path}")