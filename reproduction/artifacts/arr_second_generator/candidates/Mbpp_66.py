def pos_count(lst):
    """
    Counts the number of positive numbers in a list.

    Args:
        lst (list): A list of integers.

    Returns:
        int: The number of positive numbers in the list.

    Example:
        >>> pos_count([1, -2, 3, -4])
        2
    """
    return sum(1 for num in lst if num > 0)

# Test the function
assert pos_count([1, -2, 3, -4]) == 2
assert pos_count([-1, -2, -3, -4]) == 0
assert pos_count([0, 1, 2, 3]) == 3
assert pos_count([-1, 0, 1]) == 1
