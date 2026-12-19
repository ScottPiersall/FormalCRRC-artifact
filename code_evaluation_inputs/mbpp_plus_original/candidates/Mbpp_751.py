from typing import List

def check_min_heap(arr: List[int]) -> bool:
    def is_min_heap_util(index: int, size: int):
        if size == 0 or index >= size:
            return True

        left_child = 2 * index + 1
        right_child = 2 * index + 2
        parent = index - 1

        min_index = index

        if left_child < size and arr[left_child] < arr[min_index]:
            min_index = left_child

        if right_child < size and arr[right_child] < arr[min_index]:
            min_index = right_child

        if parent >= 0 and arr[parent] > arr[min_index]:
            return False

        return is_min_heap_util(min_index, size)

    return is_min_heap_util(0, len(arr))
