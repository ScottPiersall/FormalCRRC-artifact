def ascii_value(k):
    """
    This function returns the ASCII value of a given character.

    Args:
        k (str): A single character.

    Returns:
        int: The ASCII value of the character.

    Raises:
        ValueError: If the input is not a single character.
    """
    if not isinstance(k, str) or len(k) != 1:
        raise ValueError("Input must be a single character.")
    return ord(k)

# Test the function
assert ascii_value('A') == 65
assert ascii_value('a') == 97
assert ascii_value('0') == 48
assert ascii_value('9') == 57
assert ascii_value(' ') == 32
