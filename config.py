import os

# Project Identifiers
PROJECT_NAME = "LogicFlow"
MAX_REPAIR_ATTEMPTS = 3

# Local Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE_DIR = os.path.join(os.path.dirname(BASE_DIR), "temp_work")
LOG_DIR = os.path.join(BASE_DIR, "logs", "audit")

# Member 3: AI Specialist Settings
OLLAMA_ENDPOINT = "http://localhost:11434/api/generate"
MODEL_NAME = "deepseek-coder-v2-lite"

# Member 4: DevOps/QA Settings
DOCKER_IMAGE = "logicflow-sandbox:latest"
TEST_COMMAND = "pytest"

# GitHub Configuration
GITHUB_ORG = "thrisha2812"