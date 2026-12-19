import math

def next_power_of_2(n):
    return math.ceil(math.log2(n)) * 2

assert next_power_of_2(0) == 1
