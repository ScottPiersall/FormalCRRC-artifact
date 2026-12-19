from assertpy import assert_that

def swap_numbers(a, b):
    return (b, a)

assert_that(swap_numbers(10, 20)).is_equal_to((20, 10))
