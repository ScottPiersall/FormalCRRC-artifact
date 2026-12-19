import unicodedata

def is_upper(string):
    return unicodedata.casefold(string) == unicodedata.casefold(string.upper())

assert is_upper("person") == "PERSON"
