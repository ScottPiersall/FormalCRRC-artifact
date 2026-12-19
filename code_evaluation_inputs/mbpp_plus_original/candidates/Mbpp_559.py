from typing import List

def max_sub_array_sum(a: List[int], size: int) -> int:
    if not a:
        return 0

    n = len(a)

    # Initialize the maximum sum and the starting index of the subarray
    max_sum = a[0]
    start = 0

    for i in range(1, n):
        if a[i] + max_sum < a[i]:
            max_sum = a[i]
            start = i

    # Check if the current subarray size is equal to the specified size
    if n < size:
        return max_sum

    # Slide the window of size 'size' and find the maximum sum
    for i in range(size, n):
        max_sum = max(max_sum + a[i - size] - a[i - size - size], a[i])
        start = i if max_sum == a[i] else start

    return max_sum
