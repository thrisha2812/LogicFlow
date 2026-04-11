from fastapi import FastAPI, Request, BackgroundTasks
import uvicorn
import os
# Importing the main function we built in main.py
from main import run_orchestration_loop 
from core.logger import AuditLogger
from core.git_manager import GitManager

app = FastAPI()

# Initialize the logger for the listener session
logger = AuditLogger(log_name="live_webhook_monitor")

def start_pipeline_orchestration(repo_url, project_name):
    """
    This is the Orchestrator's Main Loop triggered by the Webhook.
    It handles the logging and handoff to the core logic.
    """
    logger.log_event("Orchestrator", "Pipeline Triggered via Webhook", "START")
    
    try:
        # 1. Setup Git through the GitManager
        gm = GitManager(repo_url, project_name)
        gm.setup_workspace(logger)
        
        # 2. Call the Main Orchestration Loop from main.py
        # We pass the repo_url to main.py to start the actual repair agents
        run_orchestration_loop(repo_url)
        
        logger.log_event("Orchestrator", "Webhook-Initiated Pipeline", "SUCCESS")
        print(f"\n[***] PIPELINE COMPLETE for {project_name}")
        
    except Exception as e:
        logger.log_event("Orchestrator", "Pipeline Failure", "ERROR", {"msg": str(e)})
        print(f"[!] Webhook Pipeline Error: {e}")

@app.post("/github-webhook")
async def handle_webhook(request: Request, background_tasks: BackgroundTasks):
    """Listens for the 'Workflow Failed' signal from GitHub."""
    try:
        payload = await request.json()
        
        # Check if the payload is a 'workflow_run' and if it failed
        workflow_run = payload.get("workflow_run", {})
        conclusion = workflow_run.get("conclusion")
        action = payload.get("action")

        # GitHub sends 'completed' when the run finishes
        if action == "completed" and conclusion == "failure":
            repo_url = payload['repository']['clone_url']
            repo_name = payload['repository']['name']
            
            logger.log_event("Webhook", "Failure Detected", "SUCCESS", {"repo": repo_name})
            print(f"\n[!] ALERT: Build failure detected in {repo_name}. Triggering LogicFlow...")
            
            # Start the fix in the background so GitHub doesn't time out (10s limit)
            background_tasks.add_task(start_pipeline_orchestration, repo_url, repo_name)
            
            return {"status": "Repair sequence initiated", "repo": repo_name}
        
        return {"status": "Ignored", "reason": "Build did not fail or action not completed"}

    except Exception as e:
        logger.log_event("Webhook", "Payload Error", "ERROR", {"msg": str(e)})
        return {"status": "error", "message": "Failed to process webhook"}

if __name__ == "__main__":
    print("[*] LogicFlow Command Center Online.")
    print("[*] Listening for GitHub signals on http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)