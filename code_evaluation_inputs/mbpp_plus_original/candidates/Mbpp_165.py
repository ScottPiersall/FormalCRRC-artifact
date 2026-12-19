import string

def count_char_position(str1):
    alphabet = string.ascii_lowercase + string.ascii_uppercase
    count = 0
    for i, char in enumerate(str1):
        if char in alphabet and str1[alphabet.index(char)] == alphabet[i]:
            count += 1
    return count
