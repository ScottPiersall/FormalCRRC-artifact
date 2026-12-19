from functools import reduce

def find_remainder(arr, n):
    product = reduce((lambda x, y: (x * y) % n), arr, 1)
    return product

# Test the function
assert find_remainder([100, 10, 5, 25, 35, 14], 11) == 9
