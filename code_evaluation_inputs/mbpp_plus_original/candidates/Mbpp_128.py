import string

def long_words(n, s):
    words = s.split()
    long_words_list = [word for word in words if len(word) > n]
    return long_words_list

# Test the function
assert long_words(3, "python is a programming language") == ['python', 'programming', 'language']
