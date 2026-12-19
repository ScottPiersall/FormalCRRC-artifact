# Import the assert statement from the built-in module
from builtins import assert

def maximum(a, b):
    """
    Returns the maximum of two numbers.

    Args:
        a (int or float): The first number.
        b (int or float): The second number.

    Returns:
        int or float: The maximum of a and b.

    Examples:
        >>> maximum(5, 10)
        10
    """
    # Use the built-in max function to find the maximum of a and b
    return max(a, b)

# Test the function
assert maximum(5, 10) == 10
assert maximum(-5, 10) == 10
assert maximum(5, -10) == 5
assert maximum(-5, -10) == -5
