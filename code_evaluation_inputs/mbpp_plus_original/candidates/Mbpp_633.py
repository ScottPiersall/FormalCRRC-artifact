from functools import reduce

def pair_xor_Sum(arr, n):
    if len(arr) % 2 != 0:
        raise ValueError("Input list must have an even number of elements")

    return sum(reduce(lambda x, y: x ^ y, arr[i:i+2]) for i in range(0, len(arr), 2))

# Test the function
assert pair_xor_Sum([5, 9, 7, 6], 4) == 47
