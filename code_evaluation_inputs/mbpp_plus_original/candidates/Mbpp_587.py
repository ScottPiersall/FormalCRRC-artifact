from assertpy import assert_that

def list_tuple(listx):
    tuplex = tuple(listx)
    assert_that(tuplex).is_instance_of(tuple)
    return tuplex

assert_that(list_tuple([5, 10, 7, 4, 15, 3])).is_equal_to((5, 10, 7, 4, 15, 3))
