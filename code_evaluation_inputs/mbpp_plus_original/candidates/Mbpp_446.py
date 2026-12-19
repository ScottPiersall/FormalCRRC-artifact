from collections import Counter

def count_Occurrence(tup, lst):
    return sum(Counter(tup)['element'] for element in lst)

# Test the function
assert count_Occurrence(('a', 'a', 'c', 'b', 'd'),['a', 'b']) == 3
