def sum_list(lst1, lst2):
    """
    This function takes two lists of equal length and returns a new list where each element is the sum of the corresponding elements in the input lists.

    Args:
        lst1 (list): The first list of numbers.
        lst2 (list): The second list of numbers.

    Returns:
        list: A new list where each element is the sum of the corresponding elements in the input lists.

    Raises:
        ValueError: If the input lists are not of equal length.
    """
    if len(lst1) != len(lst2):
        raise ValueError("Input lists must be of equal length")

    return [a + b for a, b in zip(lst1, lst2)]

# Test the function
assert sum_list([10, 20, 30], [15, 25, 35]) == [25, 45, 65]
