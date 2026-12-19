def large_product(nums1, nums2, N):
    """
    This function finds the specified number of largest products from two given lists, 
    selecting one factor from each list.

    Args:
        nums1 (list): The first list of numbers.
        nums2 (list): The second list of numbers.
        N (int): The number of largest products to find.

    Returns:
        list: A list of the N largest products.
    """
    # Combine the two lists into a list of pairs
    pairs = [(x, y) for x in nums1 for y in nums2]
    
    # Sort the pairs in descending order based on their products
    pairs.sort(key=lambda pair: pair[0] * pair[1], reverse=True)
    
    # Return the products of the N largest pairs
    return [pair[0] * pair[1] for pair in pairs[:N]]

# Test the function
assert large_product([1, 2, 3, 4, 5, 6],[3, 6, 8, 9, 10, 6],3) == [60, 54, 50]
