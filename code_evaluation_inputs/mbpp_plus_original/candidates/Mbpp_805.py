from functools import reduce

def max_sum_list(lists):
    if not lists:
        return []

    sums = map(sum, lists)
    max_sum = max(sums)
    max_sum_index = sums.index(max_sum)

    return lists[max_sum_index]

# Test the function
assert max_sum_list([[1,2,3], [4,5,6], [10,11,12], [7,8,9]]) == [10, 11, 12]
