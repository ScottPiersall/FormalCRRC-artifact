def centered_hexagonal_number(n):
    """
    This function calculates the nth centered hexagonal number.
    
    A centered hexagonal number is a centered figurate number that represents a hexagon with a central dot removed.
    
    The formula for the nth centered hexagonal number is: 
    (6n^2 - 6n + 1)
    
    Args:
        n (int): The position of the centered hexagonal number.
    
    Returns:
        int: The nth centered hexagonal number.
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError("Input must be a positive integer.")
    
    return 6 * n**2 - 6 * n + 1

# Test the function
assert centered_hexagonal_number(10) == 271
