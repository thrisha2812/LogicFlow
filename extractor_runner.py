import sys
import re
import os
import json
from inference.tree_sitter_extractor import extract_function_with_context

def parse_error_line(log_path):
    """Parse the GCC log file to find the first compilation error line."""
    if not os.path.exists(log_path):
        return None
        
    with open(log_path, 'r', encoding='utf8') as log_file:
        content = log_file.read()
    
    # Matches typical gcc error log containing the line number identifier. Example: "data/samples/test.c:5:5: error"
    pattern = r"\.c:(\d+):\d+: error"
    match = re.search(pattern, content)
    
    if match:
        return int(match.group(1))
    return None

def main():
    if len(sys.argv) < 4:
        print("Usage: python extractor_runner.py <build.log> <test.c> <output.json>", file=sys.stderr)
        sys.exit(1)
        
    log_file = sys.argv[1]
    source_file = sys.argv[2]
    output_file = sys.argv[3]
    
    error_line = parse_error_line(log_file)
    
    if not error_line:
        print("No error line detected in build log.", file=sys.stderr)
        sys.exit(1)
        
    if not os.path.exists(source_file):
        print(f"Source file {source_file} not found.", file=sys.stderr)
        sys.exit(1)
        
    with open(source_file, 'r', encoding="utf8") as f:
        source_code = f.read()
        
    # Execute Tree-sitter extraction
    json_result = extract_function_with_context(source_code, error_line, "c")
    
    # Save the strictly formatted JSON
    with open(output_file, "w", encoding="utf8") as out:
        out.write(json_result)
        
    print(f"✅ Extraction Successful. Saved structural data to {output_file}")
    print(json_result)
    
if __name__ == "__main__":
    main()
