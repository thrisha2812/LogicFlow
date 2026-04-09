import subprocess
from inference.run_inference import run_inference


# ==============================
# READ CODE FROM FILE
# ==============================
def read_code(file_path):
    with open(file_path, "r") as f:
        return f.read()


# ==============================
# REPLACE ORIGINAL FILE
# ==============================
def replace_code(file_path, new_code):
    with open(file_path, "w") as f:
        f.write(new_code)


# ==============================
# RUN PYTEST
# ==============================
def run_tests():
    result = subprocess.run(
        ["pytest", "data/samples"],
        capture_output=True,
        text=True
    )

    return result.returncode == 0, result.stdout + result.stderr


# ==============================
# AUTO FIX LOOP
# ==============================
def auto_fix_loop(file_path, max_attempts=5):

    for attempt in range(max_attempts):
        print(f"\n🔁 Attempt {attempt+1}")

        # Run test on current code
        success, output = run_tests()

        if success:
            print("\n✅ ALL TESTS PASSED!")
            return

        print("\n❌ Test Failed. Extracting error...")

        # Read buggy code
        code = read_code(file_path)

        # Generate fixes
        fixes = run_inference(code, output)

        for i, fix in enumerate(fixes):
            print(f"\nTesting Fix {i+1}...")

            replace_code(file_path, fix)

            success, _ = run_tests()

            if success:
                print("\n✅ FIX SUCCESSFUL!")
                print("\nFinal Code:\n")
                print(fix)
                return
            else:
                print("❌ Failed")

    print("\n❌ Could not fix after max attempts")


# ==============================
# ENTRY POINT
# ==============================
if __name__ == "__main__":
    auto_fix_loop("data/samples/calculator.py")