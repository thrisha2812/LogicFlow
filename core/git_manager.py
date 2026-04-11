import subprocess
import os
import stat  # Add this import
import shutil
from core.logger import AuditLogger

class GitManager:
    def __init__(self, repo_url, project_name):
        self.repo_url = repo_url
        self.project_name = project_name
        # We will clone into a 'temp' folder to keep your desktop clean
        self.working_dir = os.path.abspath(f"../temp_work/{self.project_name}")

    

    def create_fix_branch(self, bug_id):
        """Creates a new branch so we don't break the main code."""
        branch_name = f"fix/logicflow-{bug_id}"
        print(f"[*] Preparing branch: {branch_name}")
        
        # Check if the branch exists and delete it to start fresh
        # This prevents the 'already exists' error during testing
        subprocess.run(["git", "branch", "-D", branch_name], stderr=subprocess.DEVNULL)
        
        # Create the branch
        subprocess.run(["git", "checkout", "-b", branch_name], check=True)
        return branch_name

    def commit_and_push(self, branch_name, message):
        print("[*] Committing the fix...")
        subprocess.run(["git", "add", "."], check=True)
        # Using a check for commits to avoid errors if nothing changed
        subprocess.run(["git", "commit", "-m", message], check=True)
        
        print(f"[*] Force pushing to {branch_name}...")
        # Added '-f' to overwrite previous test branches on the remote
        subprocess.run(["git", "push", "-f", "origin", branch_name], check=True)
        print(f"[+] SUCCESS: Fix pushed to branch {branch_name}")

    def setup_workspace(self, logger):
        import stat
        
        # In Python 3.12+, the handler receives (function, path, exception_instance)
        def on_rm_exc(func, path, exc_info):
            """
            New Python 3.12+ handler:
            If a file is read-only, make it writable and retry the deletion.
            """
            os.chmod(path, stat.S_IWRITE)
            func(path)

        try:
            if os.path.exists(self.working_dir):
                print(f"[*] Force-cleaning existing workspace: {self.working_dir}")
                # Use 'onexc' instead of 'onerror'
                shutil.rmtree(self.working_dir, onexc=on_rm_exc)
            
            # Ensure the parent temp folder exists
            os.makedirs(os.path.dirname(self.working_dir), exist_ok=True)
            
            print(f"[*] Cloning fresh repository: {self.repo_url}")
            subprocess.run(["git", "clone", self.repo_url, self.working_dir], check=True)
            
            # Move into the cloned directory
            os.chdir(self.working_dir)
            
            logger.log_event("GitManager", "Clone Repository", "SUCCESS", {"url": self.repo_url})
            
        except Exception as e:
            logger.log_event("GitManager", "Clone Repository", "FAILED", {"error": str(e)})
            raise
if __name__ == "__main__":
    # Test it with your own repo URL
    gm = GitManager("https://github.com/thrisha2812/LogicFlow-Test-Target.git", "LogicFlow")
    gm.setup_workspace()
    gm.create_fix_branch("001")