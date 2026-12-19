def odd_num_sum(n):
    """
    This function calculates the sum of the fourth power of the first n odd natural numbers.

    Args:
        n (int): The number of odd natural numbers to consider.

    Returns:
        int: The sum of the fourth power of the first n odd natural numbers.
    """
    # Initialize the sum to 0
    total_sum = 0
    
    # Loop through the first n odd natural numbers
    for i in range(1, n * 2, 2):
        # Calculate the fourth power of the current odd number
        fourth_power = i ** 4
        
        # Add the fourth power to the total sum
        total_sum += fourth_power
    
    # Return the total sum
    return total_sum

# Test the function
assert odd_num_sum(2) == 82
