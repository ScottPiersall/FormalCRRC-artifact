from typing import List

def is_Monotonic(A: List[int]) -> bool:
    # Check if the array is monotonically increasing
    if len(A) > 1 and A[1] >= A[0]:
        for i in range(1, len(A)):
            if A[i] < A[i-1]:
                return False
        return True

    # Check if the array is monotonically decreasing
    elif len(A) > 1 and A[1] <= A[0]:
        for i in range(1, len(A)):
            if A[i] > A[i-1]:
                return False
        return True

    # If the array has only one element or is empty, it is monotonic
    else:
        return True

# Test the function
assert is_Monotonic([6, 5, 4, 4]) == True
assert is_Monotonic([1, 2, 2, 3]) == True
assert is_Monotonic([6, 5, 4, 7]) == True
assert is_Monotonic([1, 1, 1]) == True
assert is_Monotonic([1, 1, 2]) == True
assert is_Monotonic([1, 2, 6, 1]) == False
