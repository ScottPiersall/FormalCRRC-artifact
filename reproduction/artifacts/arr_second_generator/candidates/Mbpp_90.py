def len_log(list1):
    """
    This function finds the length of the longest word in a given list of words.

    Args:
        list1 (list): A list of words.

    Returns:
        int: The length of the longest word in the list.

    Raises:
        ValueError: If the input is not a list or if the list is empty.
    """
    if not isinstance(list1, list) or len(list1) == 0:
        raise ValueError("Input must be a non-empty list of words.")

    return max(len(word) for word in list1)

# Test the function
assert len_log(["python","PHP","bigdata"]) == 7
