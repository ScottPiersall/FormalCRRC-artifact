import re

def extract_values(text):
    """
    Extract values between quotation marks from a string.

    Args:
        text (str): The input string.

    Returns:
        list: A list of extracted values.
    """
    # Use regular expression to find all substrings enclosed in double quotes
    pattern = r'"([^"]*)"'
    matches = re.findall(pattern, text)
    
    return matches

# Test the function
assert extract_values('"Python", "PHP", "Java"') == ['Python', 'PHP', 'Java']
