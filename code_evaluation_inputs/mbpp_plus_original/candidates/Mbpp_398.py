from functools import reduce

def sum_of_digits(nums):
    return sum(int(digit) for num in nums for digit in str(num))

# Test the function
assert sum_of_digits([10,2,56]) == 14
