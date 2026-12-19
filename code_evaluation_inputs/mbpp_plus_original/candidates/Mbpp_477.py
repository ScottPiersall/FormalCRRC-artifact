import string

def is_lower(string):
    return string.lower(string) == string

assert is_lower("InValid") == "invalid"
