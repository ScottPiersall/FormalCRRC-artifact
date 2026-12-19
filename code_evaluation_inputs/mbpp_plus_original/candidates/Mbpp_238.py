import re

def number_of_substrings(str1):
    # Use regular expressions to find all non-empty substrings
    # The findall() method returns a list of all non-overlapping matches of pattern in string, or [] if no match is found
    return len(re.findall(r'.', str1))

# Test the function
assert number_of_substrings("abc") == 6
