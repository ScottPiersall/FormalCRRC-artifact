import re

def replace_blank(str1, char):
    return re.sub(' ', char, str1)

# Test the function
assert replace_blank("hello people", '@') == "hello@people"
