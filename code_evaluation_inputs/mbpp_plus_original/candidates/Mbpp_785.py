import ast

def tuple_str_int(test_str):
    if not test_str.startswith('(') or not test_str.endswith(')'):
        raise ValueError("Invalid tuple string format")

    try:
        return ast.literal_eval(test_str)
    except (SyntaxError, ValueError):
        raise ValueError("Invalid tuple string format")

# Test the function
assert tuple_str_int("(7, 8, 9)") == (7, 8, 9)
