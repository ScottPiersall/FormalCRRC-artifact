def check_greater(arr, number):
    """
    This function checks whether the entered number is greater than all elements of the given array.

    Args:
        arr (list): A list of numbers.
        number (int): The number to be checked.

    Returns:
        bool: True if the number is greater than all elements in the array, False otherwise.
    """
    return all(num < number for num in arr)

# Test the function
assert not check_greater([1, 2, 3, 4, 5], 4)
assert check_greater([1, 2, 3, 4, 5], 6)
