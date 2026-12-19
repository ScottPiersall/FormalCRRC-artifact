import functools

def reverse_words(s):
    words = s.split()
    reversed_words = functools.reduce(lambda x, y: y + ' ' + x, words[::-1])
    return reversed_words.strip()

# Test the function
assert reverse_words("python program") == "program python"
