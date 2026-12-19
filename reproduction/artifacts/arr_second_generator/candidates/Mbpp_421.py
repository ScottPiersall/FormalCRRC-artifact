def concatenate_tuple(test_tup):
    """
    Concatenates each element of a tuple by the delimiter.

    Args:
        test_tup (tuple): The input tuple to be concatenated.

    Returns:
        str: A string where each element of the tuple is concatenated by the delimiter.
    """
    return '-'.join(map(str, test_tup))

# Test the function
assert concatenate_tuple(("ID", "is", 4, "UTS")) == 'ID-is-4-UTS'
