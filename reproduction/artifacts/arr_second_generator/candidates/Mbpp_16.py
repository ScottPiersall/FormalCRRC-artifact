import re

def text_lowercase_underscore(text):
    """
    Returns True if the input string contains sequences of lowercase letters joined with an underscore, False otherwise.
    
    Parameters:
    text (str): The input string to check.
    
    Returns:
    bool: True if the input string contains sequences of lowercase letters joined with an underscore, False otherwise.
    """
    # Use regular expression to match one or more lowercase letters followed by an underscore
    pattern = r"[a-z]+_[a-z]+"
    # Use re.search to search for the pattern in the text
    return bool(re.search(pattern, text))

# Test the function
assert text_lowercase_underscore("aab_cbbbc")
