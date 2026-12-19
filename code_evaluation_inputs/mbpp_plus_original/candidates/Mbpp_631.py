import re

def replace_spaces(text):
    return re.sub(' ', '_', text).replace('_', ' ')

# Test the function
assert replace_spaces('Jumanji The Jungle') == 'Jumanji_The_Jungle'
