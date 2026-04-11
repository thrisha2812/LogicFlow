#include<stdio.h>

int divide(int a, int b) {
    int result = a / b    // SYNTAX ERROR: missing semicolon
    return result;
}

int main() {
    int x = divide(10, 0);
    return 0;
}
