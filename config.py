import os

# --- ORCHESTRATOR SETTINGS ---
MAX_REPAIR_ATTEMPTS = 5
WORKSPACE_NAME = "temp_work"

# --- AI SETTINGS (For Member 3) ---
# If using Ollama locally, this is usually the default URL
OLLAMA_BASE_URL = "http://localhost:11434"
PRIMARY_MODEL = "codellama"  # or "deepseek-coder", "llama3", etc.

# --- QA & DEVOPS SETTINGS (For Member 4) ---
# The name of the Docker image that will run the tests
DOCKER_IMAGE_NAME = "logicflow-verifier"
TEST_TIMEOUT_SECONDS = 300  # Kill the test if it takes longer than 5 mins

# --- PATH LOGIC ---
# Automatically find the root directory of the project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(BASE_DIR, "logs", "audit")