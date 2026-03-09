def get_circle_area(radius):
    # Bug: Using (r + r) instead of (r * r)
    # This is a semantic error, not a syntax error.
    return 3.14 * (radius + radius)