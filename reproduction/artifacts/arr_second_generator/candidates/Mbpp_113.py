def check_integer(text):
    """
    Checks if a given string represents an integer or not.

    Args:
        text (str): The input string to be checked.

    Returns:
        bool: True if the string represents an integer, False otherwise.
    """
    try:
        int(text)
        return True
    except ValueError:
        return False

# Test cases
assert check_integer("123") == True
assert check_integer("-456") == True
assert check_integer("python") == False
assert check_integer("123.45") == False
assert check_integer("abc") == False
