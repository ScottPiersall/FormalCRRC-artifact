from functools import (reduce)

def large_product(nums1, nums2, N):
    # Zip the two lists together, then sort the pairs
    pairs = sorted(zip(nums1, nums2), key=lambda x: x[0] * x[1], reverse=True)

    # Extract the first N largest products
    return [pair[0]*pair[1] for pair in pairs[:N]]
