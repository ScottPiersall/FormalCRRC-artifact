def comb_sort(nums):
    """
    Sorts a list of elements using the comb sort algorithm.

    Args:
        nums (list): A list of elements to be sorted.

    Returns:
        list: A sorted list of elements.
    """
    def get_next_gap(gap):
        """Calculates the next gap for the comb sort algorithm."""
        gap = (gap * 10) // 13
        if gap < 1:
            return 1
        return gap

    n = len(nums)
    gap = n
    swapped = True

    while gap != 1 or swapped:
        gap = get_next_gap(gap)
        swapped = False

        for i in range(0, n - gap):
            j = i + gap
            if nums[i] > nums[j]:
                nums[i], nums[j] = nums[j], nums[i]
                swapped = True

    return nums

# Test the function
assert comb_sort([5, 15, 37, 25, 79]) == [5, 15, 25, 37, 79]
