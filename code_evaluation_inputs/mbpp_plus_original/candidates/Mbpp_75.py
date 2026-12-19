from functools import reduce

def find_tuples(test_list, K):
    return [tup for tup in test_list if all(x % K == 0 for x in tup)]

# Test the function
assert find_tuples([(6, 24, 12), (7, 9, 6), (12, 18, 21)], 6) == [(6, 24, 12)]
