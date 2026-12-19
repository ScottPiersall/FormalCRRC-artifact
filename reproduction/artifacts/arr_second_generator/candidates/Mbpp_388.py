import math

def highest_Power_of_2(n):
    """
    This function finds the highest power of 2 that is less than or equal to n.
    
    Parameters:
    n (int): The input number.
    
    Returns:
    int: The highest power of 2 that is less than or equal to n.
    """
    # Calculate the base-2 logarithm of n and round down to the nearest integer
    # This gives us the highest power of 2 that is less than or equal to n
    return 2 ** math.floor(math.log2(n))

# Test the function
assert highest_Power_of_2(10) == 8
print(highest_Power_of_2(10))  # Output: 8
