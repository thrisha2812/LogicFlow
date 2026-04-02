import ast
import json
import os

def analyze_failure_logic():
    # 1. Load the latest Triage Report
    log_dir = os.path.abspath("../logs/audit")
    files = [os.path.join(log_dir, f) for f in os.listdir(log_dir) if f.endswith('.json')]
    if not files: 
        print("[!] No audit logs found.")
        return
    
    latest_log = max(files, key=os.path.getctime)
    with open(latest_log, 'r') as f:
        report = json.load(f)
    
    target_file = report['telemetry']['target_file']
    failing_line = report['telemetry']['failing_line']
    file_path = os.path.abspath(f"../data/samples/{target_file}")

    print(f"[*] Analyzing {target_file}. (Target: Line {failing_line})")

    with open(file_path, 'r') as f:
        source_code = f.read()

    # 2. Parse the AST
    tree = ast.parse(source_code)
    print("\n--- SEMANTIC LOGIC MAP ---")
    
    found_logic = False
    semantic_metadata = [] # To store the nodes we find

    # 3. SMART SCAN: Find the logic closest to the failing line
    for node in ast.walk(tree):
        if isinstance(node, (ast.BinOp, ast.Return, ast.Assign)):
            current_node_line = getattr(node, 'lineno', -1)
            
            if abs(current_node_line - failing_line) <= 2:
                found_logic = True
                print(f"[+] Logic localized at Line {current_node_line}: {type(node).__name__}")
                
                # Deep scan the identified logic
                for sub in ast.walk(node):
                    node_info = {"type": type(sub).__name__}
                    
                    if isinstance(sub, ast.BinOp):
                        node_info["op"] = type(sub.op).__name__
                        print(f"    -> Semantic Op: {node_info['op']}")
                    elif isinstance(sub, ast.Name):
                        node_info["id"] = sub.id
                        print(f"    -> Variable: {sub.id}")
                    elif isinstance(sub, ast.Constant):
                        node_info["value"] = sub.value
                        print(f"    -> Constant: {sub.value}")
                    
                    semantic_metadata.append(node_info)
                break

    # 4. FINAL STEP: Update the Audit Log with Semantic Data
    if found_logic:
        report['semantic_analysis'] = {
            "localized_line": current_node_line,
            "logic_skeleton": semantic_metadata,
            "status": "READY_FOR_REPAIR"
        }
        
        # Save the updated report back to the SAME JSON file
        with open(latest_log, 'w') as f:
            json.dump(report, f, indent=4)
        
        print(f"\n[+] SUCCESS: Audit log updated with Semantic Map.")
        print(f"[*] Path: {latest_log}")
    else:
        print("[!] No nearby logic found. Check file synchronization.")

if __name__ == "__main__":
    analyze_failure_logic()