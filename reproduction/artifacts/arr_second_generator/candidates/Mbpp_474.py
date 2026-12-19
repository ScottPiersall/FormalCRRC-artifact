def replace_char(str1, ch, newch):
    """
    Replace all occurrences of a character in a string with a new character.

    Args:
        str1 (str): The input string.
        ch (str): The character to be replaced.
        newch (str): The new character.

    Returns:
        str: The modified string with all occurrences of ch replaced by newch.
    """
    return str1.replace(ch, newch)

# Test the function
assert replace_char("polygon",'y','l') == "pollgon"
