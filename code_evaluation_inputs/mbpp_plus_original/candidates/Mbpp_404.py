from assertpy import assert_that

def minimum(a, b):
    if a < b:
        return a
    else:
        return b

assert_that(minimum(1, 2)).is_equal_to(1)
