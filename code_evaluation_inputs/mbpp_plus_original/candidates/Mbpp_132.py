from functools import reduce

def tup_string(tup1):
    return reduce(lambda x, y: x + y, tup1)

# Test the function
assert tup_string(('e', 'x', 'e', 'r', 'c', 'i', 's', 'e', 's')) == "exercises"
