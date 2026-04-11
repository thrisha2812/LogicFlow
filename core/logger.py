import json
import os
from datetime import datetime

class AuditLogger:
    def __init__(self, log_name="pipeline_audit"):
        # Find the project root and ensure the logs directory exists
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.log_dir = os.path.join(self.base_dir, "logs", "audit")
        os.makedirs(self.log_dir, exist_ok=True)
        
        # Create a unique filename for this specific run
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = os.path.join(self.log_dir, f"{log_name}_{timestamp}.json")
        
        # Initialize the data structure
        self.audit_data = {
            "session_id": timestamp,
            "events": []
        }

    def log_event(self, agent_name, action, status, metadata=None):
        """Records an event in the audit trail."""
        event = {
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "action": action,
            "status": status,
            "details": metadata or {}
        }
        self.audit_data["events"].append(event)
        self.save()
        print(f"[*] [LOG] {agent_name}: {action} -> {status}")

    def save(self):
        """Saves the current audit data to the JSON file."""
        with open(self.log_file, "w") as f:
            json.dump(self.audit_data, f, indent=4)

# Example usage for testing
if __name__ == "__main__":
    logger = AuditLogger()
    logger.log_event("Orchestrator", "Session Start", "SUCCESS")