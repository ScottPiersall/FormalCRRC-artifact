import re

def words_string(s):
    """
    Splits a string of words separated by commas or spaces into a list of words.

    Parameters:
    s (str): The input string of words.

    Returns:
    list: A list of words.
    """
    # Use the re.findall function to find all words in the string
    words = re.findall(r'\b\w+\b', s)
    return words
