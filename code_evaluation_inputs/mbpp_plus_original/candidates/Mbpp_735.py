import functools

def toggle_middle_bits(n):
    # Use functools.reduce to shift the bits to the right and then XOR them with 1
    # This way, we can toggle the middle bits without affecting the first and the last bit
    return functools.reduce(lambda x, shift: (x >> 1) | (x & 1 << (31 - shift)), range(1, 31), n)

# Test the function
assert toggle_middle_bits(9) == 15
