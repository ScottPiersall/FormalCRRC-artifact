from typing import List

def minSubArraySum(nums: List[int]) -> int:
    if not nums:
        return 0

    min_sum = float('inf')
    current_sum = 0

    for num in nums:
        current_sum += num
        if current_sum > 0:
            min_sum = min(min_sum, current_sum)
        elif current_sum < min_sum:
            min_sum = current_sum
        current_sum = max(0, current_sum)

    return min_sum
