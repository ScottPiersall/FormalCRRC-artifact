from functools import reduce

def differ_At_One_Bit_Pos(a: int, b: int):
    if a == b:
        return False
    if abs(a - b) == 1:
        return True
    return bool(reduce(lambda x, y: x ^ y, list(format(a, '032b')), 0) & reduce(lambda x, y: x ^ y, list(format(b, '032b')), 0))

# Test the function
assert differ_At_One_Bit_Pos(13, 9) == True
