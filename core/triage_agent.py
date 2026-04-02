import subprocess
import json
import re
import os
from datetime import datetime

def run_triage(test_path, target_file):
    abs_test_path = os.path.abspath(test_path)
    # Using 'logs' in the project root
    log_dir = os.path.abspath("../logs/audit") 
    
    print(f"[*] Executing Pytest on: {abs_test_path}")
    
    # Running pytest
    result = subprocess.run(
        ["pytest", abs_test_path, "--tb=short"],
        capture_output=True,
        text=True,
        shell=True,
        encoding='utf-8' 
    )
    
    full_output = result.stdout + (result.stderr if result.stderr else "")

    if result.returncode != 0:
        print("[!] Failure detected. Parsing results...")
        
        # --- FIXED REGEX SECTION ---
        # 1. This looks for the error type (e.g., ZeroDivisionError)
        error_match = re.search(r"E\s+([\w]+Error)", full_output)
        error_type = error_match.group(1) if error_match else "Error"

        # 2. This looks for the line number (e.g., :6:)
        line_match = re.search(r":(\d+):", full_output)
        failing_line = int(line_match.group(1)) if line_match else "Unknown"
        # ---------------------------

        failure_data = {
            "id": f"job_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "status": "FAILED",
            "telemetry": {
                "target_file": target_file,
                "failing_line": failing_line,
                "error_type": error_type,
                "raw_output": full_output[:1000] # Increased to see more context
            }
        }
        
        if not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)
            
        log_path = os.path.join(log_dir, f"{failure_data['id']}.json")
        
        with open(log_path, "w") as f:
            json.dump(failure_data, f, indent=4)
        
        print(f"[+] SUCCESS: Log created at {log_path}")
        print(f"    Detected Line: {failing_line}, Error: {error_type}")
        return failure_data
    
    print("[+] All tests passed.")
    return None

if __name__ == "__main__":
    # Ensure these paths are correct relative to where you run the script!
    run_triage("../data/samples/test_calculator.py", "calculator.py")