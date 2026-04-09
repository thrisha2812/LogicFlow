import ollama
import re

def generate_fix(prompt):
    response = ollama.chat(
        model="codellama:7b",
        messages=[{"role": "user", "content": prompt}]
    )
    return response["message"]["content"]

def clean_code(ai_text):
    code_blocks = re.findall(r"```(?:python)?(.*?)```", ai_text, re.DOTALL)
    if code_blocks:
        return code_blocks[0].strip()

    lines = ai_text.split("\n")
    cleaned = []

    for line in lines:
        if "corrected" in line.lower():
            continue
        if "python code" in line.lower():
            continue
        cleaned.append(line)

    return "\n".join(cleaned).strip()

def run_inference(code, error):
    fixes = []

    prompt = f"""
You are an expert Python debugger.

Buggy Code:
{code}

Error:
{error}

STRICT RULES:
- Fix the bug correctly
- Do not change unrelated code
- Return ONLY valid Python code
"""

    for i in range(2):  # Pass@k = 2
        print(f"Generating Fix {i+1}...")
        ai_text = generate_fix(prompt)
        fixes.append(clean_code(ai_text))

    return fixes