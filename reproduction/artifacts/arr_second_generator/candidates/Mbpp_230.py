def replace_blank(str1, char):
    """
    Replaces blank spaces in a string with a specified character.

    Args:
        str1 (str): The input string.
        char (str): The character to replace blank spaces with.

    Returns:
        str: The string with blank spaces replaced.
    """
    return str1.replace(' ', char)

# Test the function
assert replace_blank("hello people", '@') == "hello@people"
