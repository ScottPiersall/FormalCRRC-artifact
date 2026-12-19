from typing import List

def find_first_occurrence(A: List[int], x: int) -> int:
    left, right = 0, len(A) - 1

    while left <= right:
        mid = (left + right) // 2
        if A[mid] == x:
            if mid == 0 or A[mid - 1] != x:
                return mid
            else:
                right = mid - 1
        elif A[mid] < x:
            left = mid + 1
        else:
            right = mid - 1

    return -1

# Test the function
assert find_first_occurrence([2, 5, 5, 5, 6, 6, 8, 9, 9, 9], 5) == 1
