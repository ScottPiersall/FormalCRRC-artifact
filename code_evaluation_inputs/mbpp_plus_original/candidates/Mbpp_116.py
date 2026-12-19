from functools import reduce

def tuple_to_int(nums):
    return int(''.join(map(str, nums)))

assert tuple_to_int((1,2,3)) == 123
