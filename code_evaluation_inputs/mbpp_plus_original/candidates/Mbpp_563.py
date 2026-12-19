import re

def extract_values(text):
    matches = re.findall('"(.*?)"', text)
    return matches
