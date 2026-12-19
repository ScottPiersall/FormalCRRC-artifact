import re

def text_lowercase_underscore(text):
    if re.search(r'(?=[\w_]+)(?=\b|\W)[a-zA-Z][\w_]*[a-zA-Z]\b', text):
        return True
    else:
        return False

# Test the function
assert text_lowercase_underscore("aab_cbbbc") == True
