from functools import reduce

def concatenate_tuple(test_tup):
    delimiter = "-"
    return reduce((lambda x, y: x + delimiter + y), test_tup, "")

# Test the function
assert concatenate_tuple(("ID", "is", 4, "UTS")) == 'ID-is-4-UTS'
