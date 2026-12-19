from assertpy import assert_that

def test_three_equal(x, y, z):
    equal_numbers = 0
    if x == y and y == z:
        equal_numbers = 3
    elif x == y or y == z or x == z:
        equal_numbers = 2

    assert_that(equal_numbers).is_equal_to(3).because("All three numbers are equal.")
