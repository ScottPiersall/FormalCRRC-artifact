import math

def last_Digit_Factorial(n):
    """
    This function calculates the last digit of the factorial of a given number.

    Args:
        n (int): The input number.

    Returns:
        int: The last digit of the factorial of the input number.

    Raises:
        ValueError: If the input number is negative.
    """
    if n < 0:
        raise ValueError("Input number cannot be negative.")
    
    # Calculate the factorial using math.factorial function
    factorial = math.factorial(n)
    
    # Return the last digit of the factorial
    return factorial % 10

# Test the function
assert last_Digit_Factorial(4) == 4
