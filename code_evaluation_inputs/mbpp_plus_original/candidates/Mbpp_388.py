import math

def highest_Power_of_2(n):
    if n == 0:
        return 0
    else:
        return int(math.log2(n))

# Test the function
assert highest_Power_of_2(10) == 8
