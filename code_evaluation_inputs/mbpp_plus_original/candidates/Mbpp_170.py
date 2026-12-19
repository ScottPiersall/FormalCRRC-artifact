from functools import reduce

def sum_range_list(list1, m, n):
    if m < 0 or n >= len(list1) or m > n:
        raise ValueError("Invalid indices")
    return sum(list1[m:n])

# Test the function
assert sum_range_list([2,1,5,6,8,3,4,9,10,11,8,12], 8, 10) == 29
