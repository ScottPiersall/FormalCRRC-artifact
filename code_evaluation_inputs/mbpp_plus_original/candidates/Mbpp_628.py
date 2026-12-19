import urllib.parse

def replace_spaces(string):
    return urllib.parse.quote(string)

assert replace_spaces("My Name is Dawood") == 'My%20Name%20is%20Dawood'
