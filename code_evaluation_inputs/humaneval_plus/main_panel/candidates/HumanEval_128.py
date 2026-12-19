from functools import reduce

def prod_signs(arr):
    if not arr:
        return None

    signs = reduce(lambda x, y: x * (1 if y > 0 else (-1 if y < 0 else 0)), arr, 1)
    magnitudes = reduce(lambda x, y: x + abs(y), arr, 0)

    return signs * magnitudes
