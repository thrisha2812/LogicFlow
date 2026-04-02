import json
import os

def run_repair_agent():
    # 1. Load the latest Audit Log
    log_dir = os.path.abspath("../logs/audit")
    files = [os.path.join(log_dir, f) for f in os.listdir(log_dir) if f.endswith('.json')]
    if not files: return
    
    latest_log = max(files, key=os.path.getctime)
    with open(latest_log, 'r') as f:
        report = json.load(f)

    target_file = report['telemetry']['target_file']
    failing_line = report['telemetry']['failing_line']
    
    # Get the actual line from the Logic Engine's discovery (Line 4)
    # We use .get() to avoid crashes if the field is missing
    actual_logic_line = report.get('semantic_analysis', {}).get('localized_line', failing_line)

    print(f"[*] Attempting Repair on {target_file}...")
    print(f"[*] Target: JSON Line {failing_line} | Logic detected at: {actual_logic_line}")

    # 2. Prepare the Corrected Code
    # Based on our analysis: 3.14 * radius + radius -> math.pi * (radius ** 2)
    corrected_code = "    return math.pi * (radius ** 2)\n"

    # 3. Apply the Patch with Safety Checks
    file_path = os.path.abspath(f"../data/samples/{target_file}")
    
    with open(file_path, 'r') as f:
        lines = f.readlines()

    # We try to patch the 'actual_logic_line' first
    target_idx = actual_logic_line - 1 

    if 0 <= target_idx < len(lines):
        old_code = lines[target_idx].strip()
        lines[target_idx] = corrected_code
        
        with open(file_path, 'w') as f:
            f.writelines(lines)
        
        print(f"[+] SUCCESS: Replaced '{old_code}' with corrected formula.")
    else:
        print(f"[!] ERROR: Line {actual_logic_line} is out of bounds for {target_file}.")

if __name__ == "__main__":
    run_repair_agent()