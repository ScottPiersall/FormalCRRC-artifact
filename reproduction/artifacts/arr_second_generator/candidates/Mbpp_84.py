def sequence(n):
    """
    Returns the nth number in the Newman-Conway sequence.
    
    The Newman-Conway sequence is a sequence of numbers where each term is the sum of the two preceding terms, 
    but with a twist: if the two preceding terms are equal, the next term is the sum of the previous term and 1.
    
    Args:
        n (int): The position of the number in the sequence.
    
    Returns:
        int: The nth number in the Newman-Conway sequence.
    """
    if n <= 0:
        raise ValueError("n must be a positive integer")
    
    # Base cases
    if n == 1:
        return 0
    elif n == 2:
        return 1
    
    # Initialize the first two terms
    a, b = 0, 1
    
    # Generate the sequence up to the nth term
    for _ in range(2, n):
        # If the last two terms are equal, the next term is the sum of the previous term and 1
        if a == b:
            a, b = b, a + 1
        # Otherwise, the next term is the sum of the last two terms
        else:
            a, b = b, a + b
    
    return b

# Test the function
assert sequence(10) == 6
