import re

def is_nested(string):
    if not string:
        return False

    pattern = r'\[(?P<brackets>[\[]*(?:\[(?P=brackets)|[^\]\]]+))*\]'
    match = re.search(pattern, string)

    if not match:
        return False

    nested_brackets = match.group('brackets')
    return len(nested_brackets) > 1 or (len(nested_brackets) == 1 and nested_brackets[0] != '[]')
