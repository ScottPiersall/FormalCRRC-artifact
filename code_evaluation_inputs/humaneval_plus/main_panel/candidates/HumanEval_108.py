from functools import reduce
from operator import add

def count_nums(arr):
    """
    Count the number of elements in the array that have a sum of digits > 0.
    If a number is negative, then its first signed digit will be negative.
    """
    def sum_of_digits(n):
        return sum(abs(int(digit)) for digit in str(n))

    return len(list(filter(lambda x: sum_of_digits(x) > 0, arr)))

# Test cases
print(count_nums([]) == 0)
print(count_nums([-1, 11, -11]) == 1)
print(count_nums([1, 1, 2]) == 3)
