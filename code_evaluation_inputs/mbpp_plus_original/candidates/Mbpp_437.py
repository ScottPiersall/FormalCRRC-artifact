import string

def remove_odd(str1):
    odd_chars = string.ascii_lowercase[::2] + string.ascii_uppercase[::2]
    result = ""
    for char in str1:
        if char not in odd_chars:
            result += char
    return result
