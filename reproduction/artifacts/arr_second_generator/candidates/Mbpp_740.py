def tuple_to_dict(test_tup):
    """
    Convert a tuple to a key-value dictionary using adjacent elements.

    Args:
        test_tup (tuple): A tuple of integers.

    Returns:
        dict: A dictionary where each element in the tuple is a key-value pair.

    Raises:
        ValueError: If the tuple has an odd number of elements.
    """
    if len(test_tup) % 2 != 0:
        raise ValueError("Tuple must have an even number of elements")

    return {test_tup[i]: test_tup[i+1] for i in range(0, len(test_tup), 2)}

# Test the function
assert tuple_to_dict((1, 5, 7, 10, 13, 5)) == {1: 5, 7: 10, 13: 5}
