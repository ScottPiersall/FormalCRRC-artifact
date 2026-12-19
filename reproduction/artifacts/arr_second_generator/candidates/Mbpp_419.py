import math

def round_and_sum(list1):
    """
    This function rounds every number in a given list of numbers and returns the total sum multiplied by the length of the list.

    Args:
        list1 (list): A list of numbers.

    Returns:
        int: The total sum multiplied by the length of the list.
    """
    # Round every number in the list to the nearest integer
    rounded_list = [math.floor(num + 0.5) if num % 1 != 0 else num for num in list1]
    
    # Calculate the total sum of the rounded list
    total_sum = sum(rounded_list)
    
    # Multiply the total sum by the length of the list
    result = total_sum * len(list1)
    
    return result

# Test the function
assert round_and_sum([22.4, 4.0, -16.22, -9.10, 11.00, -12.22, 14.20, -5.20, 17.50]) == 243
