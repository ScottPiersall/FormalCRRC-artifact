from collections import Counter

def max_occurrences(nums):
    """
    This function finds the item with maximum frequency in a given list.

    Args:
        nums (list): A list of integers.

    Returns:
        int: The item with maximum frequency in the list.

    Raises:
        ValueError: If the input list is empty.
    """
    if not nums:
        raise ValueError("Input list is empty")

    # Count the frequency of each item in the list
    freq = Counter(nums)

    # Find the item with maximum frequency
    max_freq_item = max(freq, key=freq.get)

    return max_freq_item

# Test the function
assert max_occurrences([2,3,8,4,7,9,8,2,6,5,1,6,1,2,3,2,4,6,9,1,2]) == 2
