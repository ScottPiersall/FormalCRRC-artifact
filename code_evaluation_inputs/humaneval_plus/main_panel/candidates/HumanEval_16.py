from collections import Counter

def count_distinct_characters(string: str) -> int:
    """ Given a string, find out how many distinct characters (regardless of case) does it consist of
    >>> count_distinct_characters('xyzXYZ')
    3
    >>> count_distinct_characters('Jerry')
    4
    """
    # Convert the string to lowercase and use Counter to count the frequency of each character
    lowercase_string = string.lower()
    character_count = Counter(lowercase_string)

    # Return the number of unique characters by summing the values in the Counter object
    return sum(character_count.values())
