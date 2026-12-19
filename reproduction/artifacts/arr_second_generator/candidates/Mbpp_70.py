def get_equal(Input):
    """
    This function checks whether all the given tuples have equal length or not.

    Args:
        Input (list): A list of tuples.

    Returns:
        bool: True if all tuples have equal length, False otherwise.
    """
    # Check if the input is a list
    if not isinstance(Input, list):
        raise TypeError("Input must be a list of tuples.")

    # Check if all elements in the list are tuples
    if not all(isinstance(t, tuple) for t in Input):
        raise TypeError("Input must be a list of tuples.")

    # Get the length of the first tuple
    length = len(Input[0])

    # Check if all tuples have the same length
    return all(len(t) == length for t in Input)


# Test the function
assert get_equal([(11, 22, 33), (44, 55, 66)])
assert not get_equal([(11, 22, 33), (44, 55)])
assert not get_equal([(11, 22, 33), (44, 55, 66, 77)])
