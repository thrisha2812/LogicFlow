from fastapi import FastAPI, Request, BackgroundTasks
import uvicorn
from logger import AuditLogger
from git_manager import GitManager

app = FastAPI()
logger = AuditLogger(log_name="webhook_session")

def start_pipeline_orchestration(repo_url, project_name):
    """
    This is the Orchestrator's Main Loop. 
    It ties all your agents together.
    """
    logger.log_event("Orchestrator", "Pipeline Triggered", "START")
    
    try:
        # 1. Setup Git
        gm = GitManager(repo_url, project_name)
        gm.setup_workspace(logger)
        
        # 2. Kick off the Agents (Triage, Logic, Repair)
        # Note: In the final version, you'll call: triage_agent.run() here.
        logger.log_event("Orchestrator", "Handoff to Triage Agent", "PENDING")
        
        print(f"\n[***] PIPELINE ACTIVE for {project_name}")
        
    except Exception as e:
        logger.log_event("Orchestrator", "Pipeline Failure", "ERROR", {"msg": str(e)})

@app.post("/github-webhook")
async def handle_webhook(request: Request, background_tasks: BackgroundTasks):
    """Listens for the 'Workflow Failed' signal from GitHub."""
    payload = await request.json()
    
    # Check if the workflow actually failed
    if payload.get("action") == "completed" and payload.get("workflow_run", {}).get("conclusion") == "failure":
        repo_url = payload['repository']['clone_url']
        repo_name = payload['repository']['name']
        
        logger.log_event("Webhook", "Failure Detected", "SUCCESS", {"repo": repo_name})
        
        # Start the fix in the background so GitHub doesn't time out
        background_tasks.add_task(start_pipeline_orchestration, repo_url, repo_name)
        
        return {"status": "Repair sequence initiated"}
    
    return {"status": "Ignored - Build did not fail"}

if __name__ == "__main__":
    print("[*] Command Center Online. Listening for GitHub signals...")
    uvicorn.run(app, host="0.0.0.0", port=8000)