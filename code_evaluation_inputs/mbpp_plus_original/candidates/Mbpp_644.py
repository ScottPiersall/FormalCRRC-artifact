from copy import copy

def reverse_Array_Upto_K(input, k):
    if k > len(input):
        raise ValueError("k should be less than or equal to the length of the array")

    reversed_array = copy(input)
    start = 0
    end = k
    while start < end:
        reversed_array[start], reversed_array[end - 1] = reversed_array[end - 1], reversed_array[start]
        start += 1
        end -= 1

    return reversed_array
