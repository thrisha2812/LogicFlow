import os
import tree_sitter_python as tspython
from tree_sitter import Language, Parser

def load_language() -> Language:
    """Loads the Python Tree-sitter grammar."""
    return Language(tspython.language(), "python")

def parse_file(file_path: str) -> tuple:
    """
    Parses a file and returns the source code bytes and the AST root node.
    """
    with open(file_path, "rb") as f:
        source_code = f.read()

    language = load_language()
    parser = Parser()
    parser.set_language(language)
    tree = parser.parse(source_code)
    
    return source_code, tree.root_node

def find_function_node(root_node, error_line: int):
    """
    Finds the smallest enclosing function definition node for a given 1-based line number.
    Returns None if no function encloses the line.
    """
    # Tree-sitter uses 0-based indexing for rows
    target_row = error_line - 1 
    matches = []

    def traverse(node):
        if node.type == 'function_definition':
            # Node start and end points are tuples: (row, column)
            if node.start_point[0] <= target_row <= node.end_point[0]:
                matches.append(node)
        for child in node.children:
            traverse(child)

    traverse(root_node)

    if not matches:
        return None

    # Return the smallest enclosing function (e.g. inner function instead of outer function)
    def node_size(n):
        return n.end_byte - n.start_byte
        
    smallest_match = min(matches, key=node_size)
    return smallest_match

def extract_semantic_context(file_path: str, error_line: int) -> dict:
    """
    Identifies the function containing the error_line and extracts its full code block.
    """
    source_code, root_node = parse_file(file_path)
    
    target_node = find_function_node(root_node, error_line)
    
    if target_node:
        start_byte = target_node.start_byte
        end_byte = target_node.end_byte
        
        start_line = target_node.start_point[0] + 1
        end_line = target_node.end_point[0] + 1
        
        # Safely extract function name
        name_node = target_node.child_by_field_name('name')
        if name_node:
            function_name = source_code[name_node.start_byte:name_node.end_byte].decode('utf-8')
        else:
            function_name = "unknown_function"
            
        function_code = source_code[start_byte:end_byte].decode('utf-8')
    else:
        # If error is not inside any function -> return full file as fallback
        function_name = "<module_level>"
        start_line = 1
        
        # End point could be None if file is legitimately empty
        if root_node and root_node.end_point:
            end_line = root_node.end_point[0] + 1 
        else:
            end_line = 1
            
        function_code = source_code.decode('utf-8')
        
    return {
        "function_name": function_name,
        "start_line": start_line,
        "end_line": end_line,
        "error_line": error_line,
        "function_code": function_code
    }

if __name__ == "__main__":
    # Small test example
    test_dir = "data"
    test_file_path = os.path.join(test_dir, "calculator.py")
    
    os.makedirs(test_dir, exist_ok=True)
    if not os.path.exists(test_file_path):
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write('''def add(a, b):
    return a + b

def complex_math(x):
    def inner_helper(y):
        # A test error would be around here
        return y * y
    return inner_helper(x) + add(x, 1)

print("Hello World")
''')

    print("--- Test 1: Extracting from inner function (line 6) ---")
    result_inner = extract_semantic_context(test_file_path, error_line=6)
    print("Function Name:", result_inner["function_name"])
    print(f"Lines: {result_inner['start_line']} to {result_inner['end_line']}")
    print("Code:\\n" + result_inner["function_code"])
    
    print("\\n--- Test 2: Extracting from module level (line 10) ---")
    result_module = extract_semantic_context(test_file_path, error_line=10)
    print("Function Name:", result_module["function_name"])
    print(f"Lines: {result_module['start_line']} to {result_module['end_line']}")
    print("Fallback activated since it's not in a function definition.")
