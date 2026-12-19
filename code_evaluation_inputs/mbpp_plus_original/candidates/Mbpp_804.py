from functools import reduce

def is_product_even(arr):
    if len(arr) == 0:
        return False

    product = reduce((lambda x, y: x * y), arr)
    return product % 2 == 0

# Test the function
assert is_product_even([1,2,3]) == False
assert is_product_even([2,3,4]) == True
