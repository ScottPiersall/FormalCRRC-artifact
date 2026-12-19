def first_repeated_char(str1):
    """
    This function finds the first repeated character in a given string.

    Args:
        str1 (str): The input string.

    Returns:
        str: The first repeated character in the string. If no repeated character is found, returns None.
    """
    char_count = {}
    for char in str1:
        if char in char_count:
            char_count[char] += 1
        else:
            char_count[char] = 1

    for char in str1:
        if char_count[char] > 1:
            return char

    return None

# Test the function
assert first_repeated_char("abcabc") == "a"
assert first_repeated_char("abcdef") == None
assert first_repeated_char("aaa") == "a"
assert first_repeated_char("aabbcc") == "a"
