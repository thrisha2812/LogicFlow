from fastapi import FastAPI, Request, BackgroundTasks
import uvicorn
import os
from main import run_orchestration_loop 
from core.logger import AuditLogger

app = FastAPI()

# Initialize the logger for the listener session
logger = AuditLogger(log_name="live_webhook_monitor")

@app.post("/github-webhook")
async def handle_webhook(request: Request, background_tasks: BackgroundTasks):
    """Listens for the 'Workflow Failed' signal from GitHub."""
    try:
        payload = await request.json()
        
        # 1. Extract metadata from GitHub Payload
        action = payload.get("action")
        workflow_run = payload.get("workflow_run", {})
        conclusion = workflow_run.get("conclusion")
        
        # 2. Extract specific error info for the agents
        repo_url = payload.get("repository", {}).get("clone_url")
        repo_name = payload.get("repository", {}).get("name")
        error_summary = workflow_run.get("display_title", "Unknown Build Failure")
        run_id = str(workflow_run.get("id", "001"))

        # 3. Check if we should trigger the pipeline
        if action == "completed" and conclusion == "failure":
            logger.log_event("Webhook", "Failure Detected", "SUCCESS", {
                "repo": repo_name,
                "run_id": run_id,
                "error": error_summary
            })
            
            print(f"\n[!] ALERT: Build failure in {repo_name} ({error_summary}).")
            print(f"[*] Triggering LogicFlow Orchestration...")
            
            # Pass the REAL data to the main orchestrator
            background_tasks.add_task(run_orchestration_loop, repo_url, run_id, error_summary)
            
            return {
                "status": "Repair sequence initiated", 
                "repo": repo_name, 
                "error_detected": error_summary
            }
        
        return {"status": "Ignored", "reason": "Build did not fail or action not completed"}

    except Exception as e:
        logger.log_event("Webhook", "Payload Error", "ERROR", {"msg": str(e)})
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    print("[*] LogicFlow Command Center Online.")
    print("[*] Listening for GitHub signals on http://0.0.0.0:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)