import re

def number_ctr(s):
    return len(re.findall(r'\d', s))

assert number_ctr('program2bedone') == 1
