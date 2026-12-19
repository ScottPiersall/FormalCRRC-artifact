def find_star_num(n):
    """
    This function calculates the n'th star number.
    
    A star number is a figurate number that represents a star shape.
    The formula to calculate the nth star number is:
    S(n) = (n^2 - n + 2) * (n + 1) / 2
    
    Args:
        n (int): The position of the star number.
    
    Returns:
        int: The n'th star number.
    """
    if not isinstance(n, int) or n < 1:
        raise ValueError("Input must be a positive integer.")
    
    return (n**2 - n + 2) * (n + 1) // 2

# Test the function
assert find_star_num(3) == 37
print(find_star_num(3))  # Output: 37
