from math import log2

def count_Set_Bits(n):
    return int(log2(n) + 1) if n > 0 else 0

assert count_Set_Bits(2) == 1
