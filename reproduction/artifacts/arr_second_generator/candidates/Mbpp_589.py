import math

def perfect_squares(a, b):
    """
    This function finds all perfect squares between two given numbers.
    
    Args:
        a (int): The lower bound (inclusive).
        b (int): The upper bound (inclusive).
    
    Returns:
        list: A list of perfect squares between a and b.
    """
    # Initialize an empty list to store perfect squares
    perfect_squares_list = []
    
    # Iterate over the range from a to b (inclusive)
    for num in range(a, b + 1):
        # Check if the square root of the number is an integer
        if math.sqrt(num) == int(math.sqrt(num)):
            # If it is, add the number to the list
            perfect_squares_list.append(num)
    
    # Return the list of perfect squares
    return perfect_squares_list

# Test the function
assert perfect_squares(1, 30) == [1, 4, 9, 16, 25]
