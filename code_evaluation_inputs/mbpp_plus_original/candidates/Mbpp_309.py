from assertpy import assert_that

def maximum(a, b):
    if a > b:
        return a
    else:
        return b

assert_that(maximum(5, 10)).is_equal_to(10)
