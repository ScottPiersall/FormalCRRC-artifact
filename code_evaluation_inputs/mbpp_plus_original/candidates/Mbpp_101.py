import sys

def kth_element(arr, k):
    if len(arr) < k:
        raise ValueError("k is greater than the length of the array")

    arr.sort()

    return arr[k - 1]

if __name__ == "__main__":
    try:
        assert kth_element([12, 3, 5, 7, 19], 2) == 3
        print("Test passed")
    except AssertionError as e:
        print("Test failed:", e)
