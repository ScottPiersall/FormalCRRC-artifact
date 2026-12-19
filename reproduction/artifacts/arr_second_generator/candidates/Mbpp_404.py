# Import the assert statement from the built-in module
from builtins import assert

# Define the function to find the minimum of two numbers
def minimum(a, b):
    """
    Returns the minimum of two numbers.

    Args:
        a (int or float): The first number.
        b (int or float): The second number.

    Returns:
        int or float: The minimum of a and b.

    Raises:
        TypeError: If a or b is not a number.
    """
    # Check if both inputs are numbers
    if not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        raise TypeError("Both inputs must be numbers")

    # Return the minimum of a and b
    return min(a, b)

# Test the function
assert minimum(1, 2) == 1
assert minimum(-1, 2) == -1
assert minimum(1.5, 2.5) == 1.5
assert minimum(-1.5, 2.5) == -1.5
