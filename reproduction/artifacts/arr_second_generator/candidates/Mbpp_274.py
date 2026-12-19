import math

def even_binomial_Coeff_Sum(n):
    """
    This function calculates the sum of even index binomial coefficients.

    Args:
        n (int): A positive integer.

    Returns:
        int: The sum of even index binomial coefficients.

    Raises:
        ValueError: If n is not a positive integer.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("Input must be a positive integer.")

    # Initialize the sum to 0
    total_sum = 0

    # Iterate over the range from 0 to n (inclusive)
    for i in range(n + 1):
        # Check if the index is even
        if i % 2 == 0:
            # Calculate the binomial coefficient using math.comb
            binomial_coeff = math.comb(n, i)
            # Add the binomial coefficient to the total sum
            total_sum += binomial_coeff

    return total_sum

# Test the function
assert even_binomial_Coeff_Sum(4) == 8
