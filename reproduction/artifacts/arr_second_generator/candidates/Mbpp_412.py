def remove_odd(l):
    """
    This function removes odd numbers from a given list and returns the remaining even numbers.

    Args:
        l (list): A list of integers.

    Returns:
        list: A list of even numbers from the input list.
    """
    return [num for num in l if num % 2 == 0]

# Test the function
assert remove_odd([1,2,3]) == [2]
print(remove_odd([1,2,3,4,5,6]))  # Output: [2, 4, 6]
print(remove_odd([7,9,11]))  # Output: []
