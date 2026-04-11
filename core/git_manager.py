import subprocess
import os
import stat
import shutil
from core.logger import AuditLogger

class GitManager:
    def __init__(self, repo_url, project_name):
        self.repo_url = repo_url
        self.project_name = project_name
        
        # Determine the Absolute Path to the project root (where main.py lives)
        current_dir = os.path.dirname(os.path.abspath(__file__)) # inside 'core'
        project_root = os.path.dirname(current_dir) # LogicFlow root
        
        self.temp_root = os.path.join(project_root, "temp_work")
        self.working_dir = os.path.join(self.temp_root, self.project_name)

    def _on_rm_exc(self, func, path, exc_info):
        """
        Helper to handle read-only files during cleanup. 
        Moved to a class method for better structure.
        """
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except Exception:
            pass

    def setup_workspace(self, logger):
        """Creates temp_work and clones the repository into it."""
        try:
            # 1. Ensure the 'temp_work' parent folder exists
            os.makedirs(self.temp_root, exist_ok=True)

            # 2. Clean up old workspace if it exists
            if os.path.exists(self.working_dir):
                print(f"[*] Force-cleaning existing workspace: {self.working_dir}")
                shutil.rmtree(self.working_dir, onexc=self._on_rm_exc)
            
            # 3. Clone fresh repository
            print(f"[*] Cloning {self.repo_url} into {self.working_dir}")
            subprocess.run(["git", "clone", self.repo_url, self.working_dir], check=True)
            
            # 4. Switch context to the working directory
            # This is vital so all subsequent git commands/agent logic works locally
            os.chdir(self.working_dir)
            
            logger.log_event("GitManager", "Workspace Setup", "SUCCESS", {"path": self.working_dir})
            
        except Exception as e:
            logger.log_event("GitManager", "Workspace Setup", "FAILED", {"error": str(e)})
            raise

    def create_fix_branch(self, bug_id):
        """Creates a new branch for the fix."""
        branch_name = f"fix/logicflow-{bug_id}"
        print(f"[*] Preparing branch: {branch_name}")
        
        os.chdir(self.working_dir)
        
        # Delete existing branch if it exists locally to avoid conflicts
        subprocess.run(["git", "branch", "-D", branch_name], stderr=subprocess.DEVNULL)
        
        # Create and checkout the branch
        subprocess.run(["git", "checkout", "-b", branch_name], check=True)
        return branch_name

    def commit_and_push(self, branch_name, message):
        """Finalizes the fix and pushes to GitHub."""
        os.chdir(self.working_dir)
        
        print("[*] Committing the fix...")
        subprocess.run(["git", "add", "."], check=True)
        
        try:
            subprocess.run(["git", "commit", "-m", message], check=True)
        except subprocess.CalledProcessError:
            print("[!] No changes to commit.")
            return False
        
        print(f"[*] Force pushing to {branch_name}...")
        subprocess.run(["git", "push", "-f", "origin", branch_name], check=True)
        print(f"[+] SUCCESS: Fix pushed to branch {branch_name}")
        return True