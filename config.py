import os

# Base paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.join(os.path.dirname(BASE_DIR), "temp_work")

# AI Settings (Member 3)
OLLAMA_URL = "http://localhost:11434"
MODEL_NAME = "deepseek-coder-v2-lite"

# Docker Settings (Member 4)
DOCKER_IMAGE = "logicflow-test-env"

# Audit Settings (Your Role)
LOG_DIR = os.path.join(BASE_DIR, "logs", "audit")