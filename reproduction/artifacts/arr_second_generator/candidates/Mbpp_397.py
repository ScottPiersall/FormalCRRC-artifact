def median_numbers(a, b, c):
    """
    This function calculates the median of three numbers.

    Args:
        a (float): The first number.
        b (float): The second number.
        c (float): The third number.

    Returns:
        float: The median of the three numbers.
    """
    # Sort the numbers in ascending order
    numbers = sorted([a, b, c])
    
    # If the numbers are in the same order, the median is the middle number
    if numbers[0] == a and numbers[1] == b and numbers[2] == c:
        return numbers[1]
    
    # If the numbers are in ascending order, the median is the middle number
    elif numbers[0] <= numbers[1] <= numbers[2]:
        return numbers[1]
    
    # If the numbers are in descending order, the median is the middle number
    elif numbers[0] >= numbers[1] >= numbers[2]:
        return numbers[1]
    
    # If the numbers are in a different order, the median is the middle number
    else:
        return numbers[1]

# Test the function
assert median_numbers(25, 55, 65) == 55.0
