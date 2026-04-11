from tree_sitter_extractor import extract_function_with_context

source_code = """
#include<stdio.h>

void helper() {
    printf("helper");
}

int divide(int a, int b) {
    int result = a / b;   // ERROR HERE
    return result;
}

int main() {
    int x = divide(10, 0);
    return 0;
}
"""

print(extract_function_with_context(source_code, 8, 'c'))
