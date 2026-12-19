from assertpy import assert_that

def cube_nums(nums):
    cubed_nums = [num ** 3 for num in nums]
    assert_that(cubed_nums).is_equal_to([1, 8, 27, 64, 125, 216, 343, 512, 729, 1000])
    return cubed_nums
