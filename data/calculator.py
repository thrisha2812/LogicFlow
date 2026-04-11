def add(a, b):
    return a + b

def complex_math(x):
    def inner_helper(y):
        # A test error would be around here
        return y * y
    return inner_helper(x) + add(x, 1)

print("Hello World")
