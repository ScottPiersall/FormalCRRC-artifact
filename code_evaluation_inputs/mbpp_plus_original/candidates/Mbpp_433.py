from assertpy import assert_that

def check_greater(arr, number):
    if number > max(arr):
        return False
    else:
        return True

assert_that(check_greater([1, 2, 3, 4, 5], 4)).is_true()
