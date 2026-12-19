from assertpy import assert_that

def swap_List(newList):
    if len(newList) < 2:
        return newList

    first_element = newList[0]
    last_element = newList[-1]
    newList[0] = last_element
    newList[-1] = first_element
    return newList

if __name__ == "__main__":
    assert_that(swap_List([12, 35, 9, 56, 24])).is_equal_to([24, 35, 9, 56, 12])
