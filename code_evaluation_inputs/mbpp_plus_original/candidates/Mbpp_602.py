from collections import Counter

def first_repeated_char(str1):
    counter = Counter(str1)
    for char in str1:
        if counter[char] > 1:
            return char
    return None

# Test the function
assert first_repeated_char("abcabc") == "a"
assert first_repeated_char("abcd") is None
