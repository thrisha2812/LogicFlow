import os
from core.git_manager import GitManager
from core.logger import AuditLogger
from core.agents import logic_engineer, ai_specialist, qa_lead

def run_orchestration_loop(repo_url, bug_id="001"):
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

        # --- PHASE 1: Fault Localization (Member 2: Logic Engineer) ---
        # Passing the directory and a sample error message (this will eventually come from logs)
        logger.log_event("Orchestrator", "Handoff to Logic Engineer", "START")
        logic_context = logic_engineer.map_fault(gm.working_dir, "AssertionError at line 42") 
        logger.log_event("Orchestrator", "Logic Analysis", "COMPLETED")

        # --- PHASE 2: AI Repair (Member 3: AI Specialist) ---
        logger.log_event("Orchestrator", "Handoff to AI Specialist", "START")
        repair_code = ai_specialist.generate_repair(logic_context)
        
        # Temporary logic to show a file change occurred
        with open(os.path.join(gm.working_dir, "fix_log.txt"), "a") as f:
            f.write(f"\nAI generated repair code: {repair_code[:20]}...")
        
        logger.log_event("Orchestrator", "AI Repair", "COMPLETED")

        # --- PHASE 3: Verification (Member 4: DevOps & QA Lead) ---
        logger.log_event("Orchestrator", "Handoff to QA Lead", "START")
        is_verified = qa_lead.verify_fix(gm.working_dir)

        if is_verified:
            logger.log_event("Orchestrator", "Verification", "PASSED")
            
            # 3. Final Submission
            pushed = gm.commit_and_push(branch_name, f"LogicFlow Auto-Fix: Resolved Bug {bug_id}")
            
            if pushed:
                logger.log_event("Orchestrator", "Pull Request", "SUBMITTED")
                print(f"\n[***] LOGICFLOW COMPLETE: Bug {bug_id} fixed and submitted.")
            else:
                print("\n[!] No changes detected to push.")
        else:
            logger.log_event("Orchestrator", "Verification", "FAILED")
            print("\n[!] Fix failed verification. Manual intervention required.")

    except Exception as e:
        logger.log_event("Orchestrator", "Critical Failure", "ERROR", {"error": str(e)})
        print(f"\n[!] Orchestration Error: {e}")

if __name__ == "__main__":
    # Test with your actual target repo
    TEST_REPO = "https://github.com/thrisha2812/LogicFlow-Test-Target.git"
    run_orchestration_loop(TEST_REPO)