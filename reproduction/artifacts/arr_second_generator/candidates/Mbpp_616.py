def tuple_modulo(test_tup1, test_tup2):
    """
    This function performs element-wise modulo operation on two tuples of the same length.

    Args:
        test_tup1 (tuple): The first tuple.
        test_tup2 (tuple): The second tuple.

    Returns:
        tuple: A tuple containing the result of element-wise modulo operation.

    Raises:
        ValueError: If the two input tuples are not of the same length.
    """
    if len(test_tup1) != len(test_tup2):
        raise ValueError("Both tuples must be of the same length")

    return tuple(a % b for a, b in zip(test_tup1, test_tup2))

# Test the function
assert tuple_modulo((10, 4, 5, 6), (5, 6, 7, 5)) == (0, 4, 5, 1)
