from assertpy import assert_that

def square_nums(nums):
    squared_nums = [num ** 2 for num in nums]
    assert_that(squared_nums).is_equal_to([1, 4, 9, 16, 25, 36, 49, 64, 81, 100])
    return squared_nums
