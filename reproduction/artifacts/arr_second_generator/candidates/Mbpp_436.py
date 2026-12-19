def neg_nos(list1):
    """
    Returns a list of negative numbers from the input list.

    Args:
        list1 (list): A list of integers.

    Returns:
        list: A list of negative integers from the input list.
    """
    return [num for num in list1 if num < 0]

# Test the function
assert neg_nos([-1,4,5,-6]) == [-1,-6]
print(neg_nos([-1,4,5,-6]))  # Output: [-1, -6]
