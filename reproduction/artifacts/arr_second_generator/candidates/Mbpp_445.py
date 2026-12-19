def index_multiplication(test_tup1, test_tup2):
    """
    This function performs index-wise multiplication of tuple elements in the given two tuples.

    Args:
        test_tup1 (tuple): The first tuple.
        test_tup2 (tuple): The second tuple.

    Returns:
        tuple: A new tuple with the result of index-wise multiplication of the input tuples.

    Raises:
        ValueError: If the input tuples are not of the same length.
    """
    # Check if the input tuples are of the same length
    if len(test_tup1) != len(test_tup2):
        raise ValueError("Input tuples must be of the same length")

    # Use zip to pair corresponding elements from the two tuples
    # and a list comprehension to multiply them
    result = tuple(a * b for a, b in zip(test_tup1, test_tup2))

    return result

# Test the function
assert index_multiplication(((1, 3), (4, 5), (2, 9), (1, 10)),((6, 7), (3, 9), (1, 1), (7, 3))) == ((6, 21), (12, 45), (2, 9), (7, 30))
