import string

def remove_uppercase(str1):
    lowercase_str = ''.join(c for c in str1 if c.lower() in str1.lower())
    return lowercase_str
