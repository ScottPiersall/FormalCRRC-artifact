from functools import (reduce)

def max_product(arr):
    if not arr:
        return 0

    # Store the maximum and minimum values for each index in the array
    max_ending_here = [arr[0]]
    min_ending_here = [arr[0]]
    max_so_far = arr[0]

    for num in arr[1:]:
        # Update max_ending_here and max_so_far
        max_ending_here.append(max(num, max_ending_here[-1] * num))
        max_so_far = max(max_so_far, max_ending_here[-1])

        # Update min_ending_here
        min_ending_here.append(min(num, min_ending_here[-1] * num))

    return max_so_far * min(min_ending_here)
