import re

def check_integer(text):
    if re.match(r'^-?\d+$', text):
        return True
    else:
        return False

assert check_integer("python") == False
