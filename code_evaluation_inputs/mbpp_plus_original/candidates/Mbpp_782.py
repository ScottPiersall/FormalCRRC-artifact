from functools import reduce

def odd_length_sum(arr):
    return sum(sum(arr[i:i+j]) for i in range(len(arr)) for j in range(1, len(arr)+1) if j % 2 != 0)

assert odd_length_sum([1,2,4]) == 14
