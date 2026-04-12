import os
from core.git_manager import GitManager
from core.logger import AuditLogger
from core.agents import logic_engineer, ai_specialist, qa_lead
from config import MAX_REPAIR_ATTEMPTS

def run_orchestration_loop(repo_url, bug_id, error_msg):
    # 1. Initialize the Audit Trail
    logger = AuditLogger(log_name=f"LogicFlow_Fix_{bug_id}")
    logger.log_event("Orchestrator", "Pipeline Start", "SUCCESS")

    try:
        # 2. Repository Management
        project_name = repo_url.split("/")[-1].replace(".git", "")
        gm = GitManager(repo_url, project_name)
        gm.setup_workspace(logger)
        
        # Create a safe branch for the fix
        branch_name = gm.create_fix_branch(bug_id)
        logger.log_event("Orchestrator", "Branch Created", "SUCCESS", {"branch": branch_name})

        # --- THE SELF-HEALING REPAIR LOOP ---
        success = False
        current_error = error_msg 

        for attempt in range(1, MAX_REPAIR_ATTEMPTS + 1):
            print(f"\n[!] REPAIR ATTEMPT {attempt}/{MAX_REPAIR_ATTEMPTS}")
            logger.log_event("Orchestrator", f"Attempt {attempt}", "START")

            # Phase 1: Fault Localization (Member 2)
            # This 'context' is the dictionary/LogicMap Member 2 returns
            context = logic_engineer.map_fault(gm.working_dir, current_error)
            
            # Phase 2: AI Repair (Member 3)
            repair_suggestion = ai_specialist.generate_repair(context, current_error)
            
            # --- FILE REWRITING (The "Hands") ---
            # We must apply the fix to the file BEFORE verification
            if context and "target_file" in context:
                target_path = os.path.join(gm.working_dir, context["target_file"])
                with open(target_path, "w") as f:
                    f.write(repair_suggestion)
                print(f"[*] Applied AI fix to {context['target_file']}")
            else:
                print("[!] Error: Member 2 did not provide a valid target_file.")
                continue

            # Phase 3: Verification (Member 4)
            if qa_lead.verify_fix(gm.working_dir):
                print(f"[+] Attempt {attempt} PASSED verification!")
                logger.log_event("Orchestrator", f"Attempt {attempt}", "PASSED")
                success = True
                break 
            else:
                print(f"[-] Attempt {attempt} FAILED verification. Re-analyzing...")
                logger.log_event("Orchestrator", f"Attempt {attempt}", "FAILED")
                # In a real scenario, current_error would be updated with the new logs here

        # --- FINAL SUBMISSION ---
        if success:
            pushed = gm.commit_and_push(branch_name, f"LogicFlow: Verified fix for {bug_id}")
            if pushed:
                logger.log_event("Orchestrator", "Pipeline", "SUCCESS")
                logger.generate_pipeline_summary("SUCCESS")
                print(f"\n[***] LOGICFLOW COMPLETE: Bug {bug_id} fixed and submitted.")
        else:
            print("[!!] Pipeline failed after maximum attempts.")
            logger.log_event("Orchestrator", "Pipeline", "FAILED_EXHAUSTED_RETRIES")
            logger.generate_pipeline_summary("FAILED_EXHAUSTED_RETRIES")

    except Exception as e:
        if 'logger' in locals():
            logger.log_event("Orchestrator", "Critical Failure", "ERROR", {"error": str(e)})
        print(f"\n[!] Orchestration Error: {e}")

if __name__ == "__main__":
    TEST_REPO = "https://github.com/thrisha2812/LogicFlow-Test-Target.git"
    MOCK_ID = "999"
    MOCK_ERROR = "AssertionError: Expected 200 but got 500 in auth_test.py"
    
    print("[*] Starting Local Dry Run...")
    run_orchestration_loop(TEST_REPO, MOCK_ID, MOCK_ERROR)