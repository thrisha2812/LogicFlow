import subprocess
import os
import shutil
try:
    from core.logger import AuditLogger
except ImportError:
    from logger import AuditLogger

class GitManager:
    def __init__(self, repo_url, project_name):
        self.repo_url = repo_url
        self.project_name = project_name
        # We will clone into a 'temp' folder to keep your desktop clean
        self.working_dir = os.path.abspath(f"../temp_work/{self.project_name}")

    def setup_workspace(self):
        """Cleans up old attempts and clones the fresh buggy repo."""
        if os.path.exists(self.working_dir):
            print(f"[*] Cleaning up old workspace: {self.working_dir}")
            shutil.rmtree(self.working_dir)
        
        print(f"[*] Cloning repository: {self.repo_url}")
        subprocess.run(["git", "clone", self.repo_url, self.working_dir], check=True)
        os.chdir(self.working_dir)

    def create_fix_branch(self, bug_id):
        """Creates a new branch so we don't break the main code."""
        branch_name = f"fix/logicflow-{bug_id}"
        print(f"[*] Creating new branch: {branch_name}")
        subprocess.run(["git", "checkout", "-b", branch_name], check=True)
        return branch_name

    def commit_and_push(self, branch_name, message):
        """Pushes the fixed code back to GitHub."""
        print("[*] Committing the fix...")
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", message], check=True)
        subprocess.run(["git", "push", "origin", branch_name], check=True)
        print(f"[+] SUCCESS: Fix pushed to branch {branch_name}")

    def setup_workspace(self, logger):
     try:
        if os.path.exists(self.working_dir):
            shutil.rmtree(self.working_dir)
        
        subprocess.run(["git", "clone", self.repo_url, self.working_dir], check=True)
        
        # Log the success
        logger.log_event("GitManager", "Clone Repository", "SUCCESS", {"url": self.repo_url})
        
     except Exception as e:
        logger.log_event("GitManager", "Clone Repository", "FAILED", {"error": str(e)})
        raise    

if __name__ == "__main__":
    # Test it with your own repo URL
    gm = GitManager("https://github.com/octocat/Spoon-Knife.git", "LogicFlow")
    gm.setup_workspace()
    gm.create_fix_branch("001")