from assertpy import assert_that

def split_Arr(l, n):
    first_part = l[:n]
    second_part = l[n:]
    result = second_part + first_part
    return result

if __name__ == "__main__":
    assert_that(split_Arr([12, 10, 5, 6, 52, 36], 2)).is_equal_to([5, 6, 52, 36, 12, 10])
