from functools import xor

def even_bit_set_number(n):
    mask = 0xAAAAAAAA
    return xor(n, mask)

# Test the function
assert even_bit_set_number(10) == 18
