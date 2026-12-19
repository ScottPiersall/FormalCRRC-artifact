from assertpy import assert_that

def search(arr):
    left, right = 0, len(arr) - 1

    while left < right:
        mid = (left + right) // 2

        if arr[mid] != arr[mid + 1] and arr[mid] != arr[mid - 1]:
            return arr[mid]

        if arr[mid] == arr[mid + 1]:
            left = mid + 1
        else:
            right = mid

    return arr[left]

assert_that(search([1, 1, 2, 2, 3])).is_equal_to(3)
