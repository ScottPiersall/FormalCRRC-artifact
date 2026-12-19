from functools import (reduce)

def find_Max_Num(arr):
    sorted_arr = sorted(arr, reverse=True)
    return int(''.join(str(i) for i in sorted_arr))

assert find_Max_Num([1,2,3]) == 321
