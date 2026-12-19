def diff_even_odd(list1):
    """
    This function calculates the difference between the first even and first odd number in a given list.
    
    Args:
        list1 (list): A list of integers.
    
    Returns:
        int: The difference between the first even and first odd number in the list.
    
    Raises:
        ValueError: If the list is empty or contains no even and no odd numbers.
    """
    
    # Check if the list is empty
    if not list1:
        raise ValueError("The list is empty.")
    
    # Separate even and odd numbers into two lists
    even_numbers = [num for num in list1 if num % 2 == 0]
    odd_numbers = [num for num in list1 if num % 2 != 0]
    
    # Check if the list contains no even and no odd numbers
    if not even_numbers or not odd_numbers:
        raise ValueError("The list contains no even and no odd numbers.")
    
    # Return the difference between the first even and first odd number
    return even_numbers[0] - odd_numbers[0]

# Test the function
assert diff_even_odd([1,3,5,7,4,1,6,8]) == 3
