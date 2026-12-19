def split(word):
    """
    Splits a string into a list of characters.

    Args:
        word (str): The input string to be split.

    Returns:
        list: A list of characters from the input string.

    Example:
        >>> split('python')
        ['p', 'y', 't', 'h', 'o', 'n']
    """
    return list(word)

# Test the function
assert split('python') == ['p', 'y', 't', 'h', 'o', 'n']
