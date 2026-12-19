from collections import Counter

def count_same_pair(nums1, nums2):
    counter = Counter(nums1)
    count = 0
    for num in nums2:
        if num in counter and counter[num] > 0:
            count += 1
            counter[num] -= 1
    return count
