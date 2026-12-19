# Import the math module for floor division
import math

def find(n, m):
    """
    This function calculates the quotient of two numbers (rounded down to the nearest integer).
    
    Args:
        n (int): The dividend.
        m (int): The divisor.
    
    Returns:
        int: The quotient of n and m, rounded down to the nearest integer.
    
    Raises:
        ZeroDivisionError: If m is zero.
    """
    # Check if the divisor is zero to avoid a ZeroDivisionError
    if m == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    
    # Use the floor division operator (//) to get the quotient
    quotient = n // m
    
    return quotient

# Test the function
assert find(10, 3) == 3
assert find(7, 2) == 3
assert find(-10, 3) == -4
assert find(10, -3) == -4
