from typing import List

def smallest_change(arr: List[int]) -> int:
    n = len(arr)
    out_of_place = 0

    for i in range(n // 2):
        if arr[i] != arr[n - i - 1]:
            out_of_place += 1

    if n % 2 == 1 and arr[n // 2] != arr[n // 2 + 1]:
        out_of_place += 1

    changes = out_of_place

    for i in range(n):
        if i == (n - i - 1) and arr[i] != arr[n - i - 1]:
            changes -= 1
        elif i != (n - i - 1) and arr[i] == arr[n - i - 1]:
            changes += 1

    return changes
