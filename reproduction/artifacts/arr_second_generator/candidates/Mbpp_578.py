def interleave_lists(list1, list2, list3):
    """
    Interleaves three lists of the same length into a single flat list.

    Args:
        list1 (list): The first list.
        list2 (list): The second list.
        list3 (list): The third list.

    Returns:
        list: A new list with elements from list1, list2, and list3 interleaved.

    Raises:
        ValueError: If the lists are not of the same length.
    """
    if len(list1) != len(list2) or len(list2) != len(list3):
        raise ValueError("Lists must be of the same length")

    result = []
    for i in range(len(list1)):
        result.append(list1[i])
        result.append(list2[i])
        result.append(list3[i])

    return result

# Test the function
assert interleave_lists([1,2,3,4,5,6,7],[10,20,30,40,50,60,70],[100,200,300,400,500,600,700]) == [1, 10, 100, 2, 20, 200, 3, 30, 300, 4, 40, 400, 5, 50, 500, 6, 60, 600, 7, 70, 700]
