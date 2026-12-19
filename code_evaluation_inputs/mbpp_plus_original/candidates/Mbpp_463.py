from functools import reduce

def max_subarray_product(arr):
    if not arr:
        return 0

    negatives = [x for x in arr if x < 0]
    positives = [x for x in arr if x > 0]

    if not positives:
        return reduce((lambda x, y: x * y), negatives, 1) * min(arr)

    max_product = reduce((lambda x, y: x * y), positives)
    min_product = reduce((lambda x, y: x * y), negatives, 1) * min(positives)

    return max(max_product, min_product)

# Test the function
assert max_subarray_product([1, -2, -3, 0, 7, -8, -2]) == 112
