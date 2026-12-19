def extract_rear(test_tuple):
    """
    This function takes a tuple of strings as input and returns a list of characters.
    Each character in the list is the last character of the corresponding string in the input tuple.

    Args:
        test_tuple (tuple): A tuple of strings.

    Returns:
        list: A list of characters, where each character is the last character of the corresponding string in the input tuple.
    """
    return [s[-1] for s in test_tuple]

# Test the function
assert extract_rear(('Mers', 'for', 'Vers')) == ['s', 'r', 's']
