from functools import reduce

def min_product_tuple(list1):
    return min(reduce(lambda x, y: [z for z in x * y], list1, list1))

# Test the function
assert min_product_tuple([(2, 7), (2, 6), (1, 8), (4, 9)]) == 8
