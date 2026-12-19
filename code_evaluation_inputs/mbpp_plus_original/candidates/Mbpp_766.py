from itertools import zip_longest

def pair_wise(l1):
    return list(zip_longest(l1, l1[1:]))

# Test the function
assert pair_wise([1,1,2,3,3,4,4,5]) == [(1, 1), (1, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5)]
