def even_Power_Sum(n):
    """
    This function calculates the sum of the first n even natural numbers raised to the fifth power.

    Args:
        n (int): The number of even natural numbers to consider.

    Returns:
        int: The sum of the first n even natural numbers raised to the fifth power.
    """
    # Initialize the sum variable to 0
    total_sum = 0
    
    # Loop through the first n even natural numbers
    for i in range(2, 2*n + 2, 2):
        # Add the fifth power of the current even number to the sum
        total_sum += i ** 5
    
    # Return the calculated sum
    return total_sum

# Test the function
assert even_Power_Sum(2) == 1056
