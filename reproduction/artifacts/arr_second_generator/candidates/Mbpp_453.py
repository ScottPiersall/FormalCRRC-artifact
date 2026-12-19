def sumofFactors(n):
    """
    This function calculates the sum of even factors of a given number.

    Args:
        n (int): The number for which the sum of even factors is to be calculated.

    Returns:
        int: The sum of even factors of the given number.
    """
    # Initialize the sum of even factors to 0
    even_factor_sum = 0
    
    # Iterate over all numbers from 1 to n (inclusive)
    for i in range(1, n + 1):
        # Check if the current number is a factor of n
        if n % i == 0:
            # Check if the current factor is even
            if i % 2 == 0:
                # Add the even factor to the sum
                even_factor_sum += i
    
    # Return the sum of even factors
    return even_factor_sum

# Test the function
assert sumofFactors(18) == 26
