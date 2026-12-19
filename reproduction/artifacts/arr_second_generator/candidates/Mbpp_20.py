def is_woodall(x):
    """
    Checks if a given number is a Woodall number.
    
    A Woodall number is a number of the form 2^(n-1) * (2^n - 1) for some integer n.
    
    Args:
        x (int): The number to check.
    
    Returns:
        bool: True if the number is a Woodall number, False otherwise.
    """
    n = 1
    while True:
        woodall = 2 ** (n - 1) * (2 ** n - 1)
        if woodall == x:
            return True
        elif woodall > x:
            return False
        n += 1

# Test the function
assert is_woodall(383)
