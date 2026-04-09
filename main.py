import subprocess
import sys
import os
from datetime import datetime
from inference.run_inference import run_inference


# ==============================
# LOGGING
# ==============================
def log(message):
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open("logs.txt", "a") as f:
        f.write(f"[{time}] {message}\n")


# ==============================
# PRINT STATUS
# ==============================
def print_status(msg):
    print(f"[INFO] {msg}")


# ==============================
# FILE HANDLING
# ==============================
def read_code(file_path):
    with open(file_path, "r") as f:
        return f.read()


def replace_code(file_path, new_code):
    with open(file_path, "w") as f:
        f.write(new_code)


def backup_code(file_path):
    with open(file_path, "r") as f:
        data = f.read()

    with open(file_path + ".bak", "w") as f:
        f.write(data)


def restore_backup(file_path):
    try:
        with open(file_path + ".bak", "r") as f:
            data = f.read()

        with open(file_path, "w") as f:
            f.write(data)

        print("🔄 Restored original file")
    except:
        print("⚠️ No backup found")


# ==============================
# GET PY FILES
# ==============================
def get_python_files(folder):
    py_files = []
    for root, dirs, files in os.walk(folder):
        for file in files:
            if file.endswith(".py") and "test" not in file:
                py_files.append(os.path.join(root, file))
    return py_files


# ==============================
# RUN TESTS
# ==============================
def run_tests():
    result = subprocess.run(
        ["pytest", "data/samples"],
        capture_output=True,
        text=True
    )
    return result.returncode == 0, result.stdout + result.stderr


# ==============================
# ERROR EXTRACTION
# ==============================
def extract_error(output):
    lines = output.split("\n")
    for line in lines:
        if "Error" in line or "AssertionError" in line:
            return line
    return output[:200]


# ==============================
# SCORING
# ==============================
def score_fix(output):
    if "AssertionError" in output:
        return 1
    if "Error" in output:
        return 2
    return 10


# ==============================
# AUTO FIX LOOP
# ==============================
def auto_fix_loop(file_path, max_attempts=5):

    backup_code(file_path)
    last_error = ""

    for attempt in range(max_attempts):
        print_status(f"Attempt {attempt+1}")
        log(f"Attempt {attempt+1}")

        success, output = run_tests()

        if success:
            print("✅ All tests passed")
            return

        error = extract_error(output)
        code = read_code(file_path)

        fixes = run_inference(code, error)

        best_score = -1
        best_fix = None

        for fix in fixes:
            replace_code(file_path, fix)

            success, new_output = run_tests()

            score = score_fix(new_output)

            if success:
                print("✅ FIX SUCCESSFUL")
                print(fix)
                return fix

            if score > best_score:
                best_score = score
                best_fix = fix

            restore_backup(file_path)

        if best_fix:
            replace_code(file_path, best_fix)

    print("❌ Failed to fix")


# ==============================
# MULTI-FILE RUNNER
# ==============================
def run_on_all_files():
    files = get_python_files("data/samples")

    for file in files:
        print(f"\n📂 Processing {file}")
        auto_fix_loop(file)


# ==============================
# ENTRY
# ==============================
if __name__ == "__main__":

    if len(sys.argv) > 1:
        auto_fix_loop(sys.argv[1])
    else:
        run_on_all_files()