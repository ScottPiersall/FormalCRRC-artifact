from typing import List

def is_Sub_Array(A: List[int], B: List[int]) -> bool:
    if not A:
        return True

    if A[0] not in B:
        return is_Sub_Array(A[1:], B[1:])

    if A[0] == B[0]:
        return is_Sub_Array(A[1:], B[1:]) or is_Sub_Array(A, B[1:])

    for i in range(len(B)):
        if B[i] == A[0]:
            return is_Sub_Array(A[1:], B[:i] + B[i+1:]) or is_Sub_Array(A, B[:i] + B[i+1:])

    return False
