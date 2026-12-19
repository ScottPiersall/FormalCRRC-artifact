def check_smaller(test_tup1, test_tup2):
    """
    This function checks if each element of the second tuple is smaller than its corresponding element in the first tuple.

    Args:
        test_tup1 (tuple): The first tuple to compare.
        test_tup2 (tuple): The second tuple to compare.

    Returns:
        bool: True if all elements in test_tup2 are smaller than their corresponding elements in test_tup1, False otherwise.
    """
    # Check if both inputs are tuples
    if not isinstance(test_tup1, tuple) or not isinstance(test_tup2, tuple):
        raise TypeError("Both inputs must be tuples")

    # Check if both tuples have the same length
    if len(test_tup1) != len(test_tup2):
        raise ValueError("Both tuples must have the same length")

    # Use zip to iterate over both tuples in parallel
    # Use all to check if all elements in test_tup2 are smaller than their corresponding elements in test_tup1
    return all(x < y for x, y in zip(test_tup1, test_tup2))

# Test the function
assert not check_smaller((1, 2, 3), (2, 3, 4))
