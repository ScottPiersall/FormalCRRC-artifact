from typing import List

def comb_sort(nums: List[int]):
    n = len(nums)
    gap = int(n ** 0.8)

    while gap > 1 or len(nums) > gap:
        gap = int(gap * 0.87 + 1.0)

        swapped = False
        for i in range(0, n - gap, gap):
            if nums[i] > nums[i + gap]:
                nums[i], nums[i + gap] = nums[i + gap], nums[i]
                swapped = True

        if not swapped:
            break

    for i in range(1, n):
        if nums[i - 1] > nums[i]:
            nums[i - 1], nums[i] = nums[i], nums[i - 1]

    return nums
