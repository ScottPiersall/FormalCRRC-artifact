def word_len(s):
    """
    This function checks whether the length of the word is odd or not.

    Args:
        s (str): The input word.

    Returns:
        bool: True if the length of the word is odd, False otherwise.
    """
    return len(s) % 2 != 0

# Test the function
assert not word_len("Hadoop")
