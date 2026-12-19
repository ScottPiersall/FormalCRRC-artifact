from collections import defaultdict

def two_unique_nums(nums):
    unique_nums = defaultdict(list)
    result = []

    for sublist in nums:
        for num in sublist:
            unique_nums[num].append(sublist)

    for num, sublists in unique_nums.items():
        if len(sublists) == 1:
            result.append(num)

    return result
