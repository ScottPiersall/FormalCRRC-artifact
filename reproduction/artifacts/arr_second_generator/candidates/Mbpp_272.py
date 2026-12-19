def rear_extract(test_list):
    """
    This function takes a list of tuples as input and returns a list containing the rear element of each tuple.

    Args:
        test_list (list): A list of tuples.

    Returns:
        list: A list containing the rear element of each tuple.
    """
    return [tup[-1] for tup in test_list]

# Test the function
assert rear_extract([(1, 'Rash', 21), (2, 'Varsha', 20), (3, 'Kil', 19)]) == [21, 20, 19]
