import re

def capital_words_spaces(str1):
    words = re.findall(r'\b[A-Z][a-z]*\b', str1)
    spaces = [' ' if word != str1 else '' for word in words]
    return ''.join(spaces) + ' ' + str1[:1].upper() + str1[1:]

assert capital_words_spaces("Python") == 'Python'
