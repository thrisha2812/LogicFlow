from tree_sitter_extractor import extract_function_with_context

source_code = """
include<stdio.h>

int divide(int a, int b) {
    int result = a / b    // ERROR: missing semicolon
    return result;
}

int main() {
    int x = divide(10, 0);
    return 0;
}
"""

print(extract_function_with_context(source_code, 5, 'c'))
