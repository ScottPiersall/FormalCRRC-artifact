```python
def check_expression(exp):
    """
    Checks if the given expression is balanced or not.

    Args:
        exp (str): The expression to be checked.

    Returns:
        bool: True if the expression is balanced, False otherwise.
    """
    stack = []
    bracket_map = {")": "(", "}": "{", "]": "["}

    for char in exp:
        if char in bracket_map.values():
            stack.append(char)
        elif char in bracket_map.keys():
            if not stack or stack.pop() != bracket_map[char]:
                return False

    return not stack

# Test cases
assert check_expression("{()}[{}]") == True
assert check_expression("{(})") == False
assert check_expression("{[()]}") == True
assert check_expression("{[()]}") == True
assert check_expression("{[({})]") == False
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression("{[({})]}") == True
assert check_expression
