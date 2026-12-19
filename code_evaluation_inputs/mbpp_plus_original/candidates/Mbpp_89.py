import math

def closest_num(N):
    sqrt_N = math.sqrt(N)
    smaller_numbers = [i for i in range(int(sqrt_N), N+1) if i*i <= N]
    return min(smaller_numbers)

# Test the function
assert closest_num(11) == 10
