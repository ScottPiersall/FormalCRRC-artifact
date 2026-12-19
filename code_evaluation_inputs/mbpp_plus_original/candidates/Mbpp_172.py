import re

def count_occurance(s):
    count = re.compile(r'std').findall(s).__len__()
    return count
