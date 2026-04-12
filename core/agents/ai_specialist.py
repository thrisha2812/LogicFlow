import requests
from config import OLLAMA_BASE_URL, PRIMARY_MODEL

def generate_repair(logic_context, error_log):
    """
    Connects to the local Ollama instance to get a fix.
    """
    prompt = f"""
    Fix the following Python bug:
    Error: {error_log}
    File: {logic_context['target_file']}
    Code: {logic_context['code_context']}
    
    Provide only the corrected code block.
    """

    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": PRIMARY_MODEL,
                "prompt": prompt,
                "stream": False
            }
        )
        return response.json().get("response", "No fix generated")
    except Exception as e:
        return f"Connection to AI failed: {str(e)}"
    
    