from doctest import assert_equal

def move_zero(num_list):
    non_zero_list = [num for num in num_list if num != 0]
    zero_list = [num for num in num_list if num == 0]
    return non_zero_list + zero_list

assert_equal(move_zero([1,0,2,0,3,4]), [1,2,3,4,0,0])
