from operator import itemgetter
from functools import (reduce)

def sort_array(arr):
    def binary_count(n):
        return bin(n).count('1')

    def sort_key(tup):
        count, num = tup
        return count, num

    sorted_arr = sorted(arr, key=lambda x: (binary_count(x), x))
    return sorted_arr
