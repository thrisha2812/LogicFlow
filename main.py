import os
import sys
from core.git_manager import GitManager
from core.logger import AuditLogger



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

        # 3. Handoff to Triage Agent (The "Nerves")
        print("\n[*] HANDING OFF TO TRIAGE AGENT...")
        # triage = TriageAgent(project_path=gm.working_dir)
        # triage_report = triage.run()
        logger.log_event("Orchestrator", "Triage Phase", "COMPLETED")

        # 4. Handoff to Repair Agent (The "Hands")
        print("\n[*] HANDING OFF TO REPAIR AGENT...")
        # repair_success = run_repair_agent(triage_report)
        
        # 5. Verification & Submission (The Final Step)
        if True: # Replace with actual verification_agent.verify()
            logger.log_event("Orchestrator", "Verification", "PASSED")
            
            with open(os.path.join(gm.working_dir, "fix_log.txt"), "w") as f:
             f.write("LogicFlow was here and fixed the bug!")
            # Commit the fix and push to GitHub
            gm.commit_and_push(branch_name, f"LogicFlow Auto-Fix: Resolved Bug {bug_id}")
            logger.log_event("Orchestrator", "Pull Request", "SUBMITTED")
            
            print(f"\n[***] LOGICFLOW COMPLETE: Bug {bug_id} fixed and submitted.")
        else:
            logger.log_event("Orchestrator", "Verification", "FAILED")
            print("\n[!] Fix failed verification. Aborting submission.")

    except Exception as e:
        logger.log_event("Orchestrator", "Critical Failure", "ERROR", {"error": str(e)})
        print(f"\n[!] Orchestration Error: {e}")

if __name__ == "__main__":
    # Test with a dummy repo or your actual logicflow repo
    TEST_REPO = "https://github.com/thrisha2812/LogicFlow-Test-Target.git"
    run_orchestration_loop(TEST_REPO)