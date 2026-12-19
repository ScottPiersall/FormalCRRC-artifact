import re

def string_to_list(string):
    return re.findall(r'\w+', string)
