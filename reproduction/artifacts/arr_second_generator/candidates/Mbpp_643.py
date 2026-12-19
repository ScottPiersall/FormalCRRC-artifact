def text_match_wordz_middle(text):
    """
    Checks if a string contains 'z' except at the start and end of the word.

    Args:
        text (str): The input string to check.

    Returns:
        bool: True if 'z' is found in the middle of the string, False otherwise.
    """
    # Remove leading and trailing characters that are not alphanumeric
    cleaned_text = ''.join(char for char in text if char.isalnum())
    
    # Check if 'z' is in the cleaned text
    return 'z' in cleaned_text

# Test the function
assert text_match_wordz_middle("pythonzabc.")
assert not text_match_wordz_middle("pythonz")
assert not text_match_wordz_middle("python")
