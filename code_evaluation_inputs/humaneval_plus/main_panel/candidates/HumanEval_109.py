from typing import List

def move_one_ball(arr: List[int]) -> bool:
    n = len(arr)
    arr.append(float('-inf'))  # Add an infinite value at the end to simplify comparisons

    # Sort the array in place using the Dutch National Flag problem approach
    i, j, k = 0, 0, n - 1
    while k > i:
        if arr[k] > arr[n - 1]:
            arr[k], arr[j] = arr[j], arr[k]
            j += 1
        elif arr[k] < arr[n - 1]:
            arr[k], arr[i] = arr[i], arr[k]
            i += 1
            k -= 1  # Move the smaller element to its correct position and decrease the right pointer

    return True if n > 1 else arr[1] <= arr[2]  # If the array is empty or has only one element, it is sorted
