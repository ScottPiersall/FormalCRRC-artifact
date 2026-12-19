from functools import reduce

def odd_num_sum(n):
    odd_numbers = list(filter(lambda x: x % 2 != 0, range(1, n+1)))
    fourth_power_sum = reduce(lambda a, b: a + b**4, odd_numbers, 0)
    return fourth_power_sum

assert odd_num_sum(2) == 82
