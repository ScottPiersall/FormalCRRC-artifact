from typing import String

def how_many_times(string: String, substring: String) -> int:
    """ Find how many times a given substring can be found in the original string. Count overlaping cases.
    >>> how_many_times('', 'a')
    0
    >>> how_many_times('aaa', 'a')
    3
    >>> how_many_times('aaaa', 'aa')
    3
    """
    count = 0
    last_index = -1
    for index, char in enumerate(string):
        if char == substring[0] and index > last_index:
            last_index = index + len(substring) - 1
            count += 1
    return count
