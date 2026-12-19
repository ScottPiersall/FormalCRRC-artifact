import math

def next_Perfect_Square(N):
    """
    This function finds the next perfect square greater than a given number.

    Args:
        N (int): The input number.

    Returns:
        int: The next perfect square greater than N.
    """
    # Calculate the square root of N and round up to the nearest integer
    next_square_root = math.ceil(math.sqrt(N))
    
    # Calculate the next perfect square
    next_perfect_square = next_square_root ** 2
    
    return next_perfect_square

# Test the function
assert next_Perfect_Square(35) == 36
print(next_Perfect_Square(35))  # Output: 36
