import re

def count_upper(s):
    """
    Given a string s, count the number of uppercase vowels in even indices.

    For example:
    count_upper('aBCdEf') returns 1
    count_upper('abcdefg') returns 0
    count_upper('dBBE') returns 0
    """
    vowels = set('AEIOU')
    upper_vowels = set()
    for i, char in enumerate(s.upper()):
        if char in vowels and i % 2 == 0:
            upper_vowels.add(char)
    return len(upper_vowels)
