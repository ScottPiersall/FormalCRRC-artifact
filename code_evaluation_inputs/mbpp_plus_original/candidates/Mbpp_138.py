from math import log2

def is_Sum_Of_Powers_Of_Two(n):
    if n <= 0:
        return False

    # Fast Doubling method
    current_bit = 1
    while current_bit <= n:
        n -= current_bit
        current_bit = 2 * current_bit

    return n == 1

# Test the function
assert is_Sum_Of_Powers_Of_Two(10) == True
