import re

def text_match_wordz(text):
    words = re.findall(r'\b\w*z\w*\b', text, re.IGNORECASE)
    return any(words)

# Test the function
assert text_match_wordz("pythonz.") == True
