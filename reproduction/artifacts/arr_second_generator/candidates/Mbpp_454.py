import re

def text_match_wordz(text):
    """
    This function checks if a given text contains a word with 'z' in it.

    Args:
        text (str): The input text to be checked.

    Returns:
        bool: True if the text contains a word with 'z', False otherwise.
    """
    # Use regular expression to find a word containing 'z'
    pattern = r'\b\w*z\w*\b'
    return bool(re.search(pattern, text))

# Test the function
assert text_match_wordz("pythonz.")
assert not text_match_wordz("python.")
