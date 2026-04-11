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
        current_error = error_msg # This allows us to update the error if a test fails

        for attempt in range(1, MAX_REPAIR_ATTEMPTS + 1):
            print(f"\n[!] REPAIR ATTEMPT {attempt}/{MAX_REPAIR_ATTEMPTS}")
            logger.log_event("Orchestrator", f"Attempt {attempt}", "START")

            # Phase 1: Fault Localization (Member 2)
            context = logic_engineer.map_fault(gm.working_dir, current_error)
            
            # Phase 2: AI Repair (Member 3)
            # Passing current_error so the AI knows exactly what it's trying to fix
            repair_suggestion = ai_specialist.generate_repair(context, current_error)
            
            # (Optional) Log the suggestion to a file for tracking
            with open(os.path.join(gm.working_dir, "fix_log.txt"), "a") as f:
                f.write(f"\nAttempt {attempt} Suggestion: {repair_suggestion[:30]}...")

            # Phase 3: Verification (Member 4)
            if qa_lead.verify_fix(gm.working_dir):
                print(f"[+] Attempt {attempt} PASSED verification!")
                logger.log_event("Orchestrator", f"Attempt {attempt}", "PASSED")
                success = True
                break 
            else:
                print(f"[-] Attempt {attempt} FAILED verification. Re-analyzing...")
                logger.log_event("Orchestrator", f"Attempt {attempt}", "FAILED")
                # Future logic: update current_error with new test failure logs here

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
        logger.log_event("Orchestrator", "Critical Failure", "ERROR", {"error": str(e)})
        print(f"\n[!] Orchestration Error: {e}")

if __name__ == "__main__":
    # Test with your target repo and a mock error message
    TEST_REPO = "https://github.com/thrisha2812/LogicFlow-Test-Target.git"
    MOCK_ID = "999"
    MOCK_ERROR = "AssertionError: Expected 200 but got 500 in auth_test.py"
    
    print("[*] Starting Local Dry Run...")
    run_orchestration_loop(TEST_REPO, MOCK_ID, MOCK_ERROR)