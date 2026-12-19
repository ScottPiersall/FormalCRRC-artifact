def check(n):
    """
    Checks if a given number is one less than twice its reverse.

    Args:
        n (int): The number to check.

    Returns:
        bool: True if the number is one less than twice its reverse, False otherwise.
    """
    # Convert the number to a string to easily reverse it
    str_n = str(n)
    
    # Reverse the string
    rev_n = str_n[::-1]
    
    # Convert the reversed string back to an integer
    int_rev_n = int(rev_n)
    
    # Check if the number is one less than twice its reverse
    return n == 2 * int_rev_n - 1

# Test the function
assert not check(70)
