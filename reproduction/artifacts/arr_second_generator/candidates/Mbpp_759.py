import re

def is_decimal(num):
    """
    Checks whether a given string is a decimal number with a precision of 2.

    Args:
        num (str): The input string to be checked.

    Returns:
        bool: True if the string is a decimal number with a precision of 2, False otherwise.
    """
    # Regular expression pattern to match a decimal number with a precision of 2
    pattern = r'^-?\d+(\.\d{1,2})?$'
    
    # Use the fullmatch function to check if the entire string matches the pattern
    return bool(re.fullmatch(pattern, num))

# Test cases
assert is_decimal('123.11')
assert is_decimal('-123.11')
assert is_decimal('123')
assert not is_decimal('123.1234')
assert not is_decimal('123.1a')
assert not is_decimal('abc')
