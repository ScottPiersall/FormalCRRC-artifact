from assertpy import assert_that

def remove_kth_element(list1, k):
    if not isinstance(list1, list) or k < 0 or k >= len(list1):
        raise ValueError("Input list and k should be a list and a valid index.")

    return [list1[i] for i in range(len(list1)) if i != k]

if __name__ == "__main__":
    assert_that(remove_kth_element([1,1,2,3,4,4,5,1], 3)).is_equal_to([1, 1, 2, 3, 4, 4, 5])
