import math

def set_left_most_unset_bit(n):
    # Find the position of the rightmost bit that is 0
    pos = math.floor(math.log2(n)) + 1
    # Shift the number to the left to clear the rightmost bits
    n <<= pos
    # Set the cleared bit to 1
    n |= 1
    return n
