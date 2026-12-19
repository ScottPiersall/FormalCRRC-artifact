from typing import List

def is_majority(arr: List[int], n: int, x: int) -> bool:
    count = 0
    candidate = arr[0]

    for num in arr:
        if count == 0:
            candidate = num
            count += 1
        elif num == candidate:
            count += 1
        else:
            count -= 1

    if count > n // 2:
        return True
    return False
