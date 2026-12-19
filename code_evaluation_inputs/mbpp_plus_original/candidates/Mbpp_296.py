from typing import List

def get_Inv_Count(arr: List[int]) -> int:
    def merge(left, right):
        result = []
        i = j = inv_count = 0

        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                inv_count += len(left) - i
                j += 1

        result.extend(left[i:])
        result.extend(right[j:])

        return result, inv_count

    def merge_sort(arr, start, end):
        if start < end:
            mid = (start + end) // 2
            merge_sort(arr, start, mid)
            merge_sort(arr, mid + 1, end)
            arr, inv_count = merge(arr[start:mid + 1], arr[mid + 1:end + 1])
            return inv_count
        return 0

    return merge_sort(arr, 0, len(arr) - 1)

# Test the function
assert get_Inv_Count([1, 20, 6, 4, 5]) == 5
