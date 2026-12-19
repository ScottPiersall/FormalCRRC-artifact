from functools import reduce

def power_base_sum(base, power):
    digits_sum = reduce(lambda x, y: x + y, [int(num) for num in str(base ** power)], 0)
    return digits_sum

# Test the function
assert power_base_sum(2, 100) == 115
