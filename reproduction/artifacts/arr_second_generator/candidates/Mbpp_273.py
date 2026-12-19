def substract_elements(test_tup1, test_tup2):
    """
    This function takes two tuples as input and returns a new tuple where the elements of the first tuple are subtracted by the elements of the second tuple with the same index.

    Args:
        test_tup1 (tuple): The first tuple.
        test_tup2 (tuple): The second tuple.

    Returns:
        tuple: A new tuple with the result of the subtraction.

    Raises:
        ValueError: If the two tuples are not of the same length.
    """
    if len(test_tup1) != len(test_tup2):
        raise ValueError("Both tuples must be of the same length")

    return tuple(a - b for a, b in zip(test_tup1, test_tup2))

# Test the function
assert substract_elements((10, 4, 5), (2, 5, 18)) == (8, -1, -13)
