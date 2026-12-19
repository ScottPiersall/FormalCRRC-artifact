def max_sum_list(lists):
    """
    Returns the list in a list of lists whose sum of elements is the highest.

    Args:
        lists (list): A list of lists containing integers.

    Returns:
        list: The list with the highest sum of elements.
    """
    # Use the built-in max function with a custom key to find the list with the highest sum
    return max(lists, key=sum)

# Test the function
assert max_sum_list([[1,2,3], [4,5,6], [10,11,12], [7,8,9]]) == [10, 11, 12]
