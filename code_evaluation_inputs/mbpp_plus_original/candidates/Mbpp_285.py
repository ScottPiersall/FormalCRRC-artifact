import re

def text_match_two_three(text):
    pattern = r'a(b{2,3})'
    match = re.search(pattern, text)
    if match:
        return True
    else:
        return False

# Test the function
assert text_match_two_three("ac") == False
assert text_match_two_three("abbb") == True
assert text_match_two_three("aabbcc") == False
assert text_match_two_three("aabbbb") == True
