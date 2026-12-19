def list_split(S, step):
    """
    Splits a list into sublists of every nth element.

    Args:
        S (list): The input list to be split.
        step (int): The interval at which the list is split.

    Returns:
        list: A list of sublists, each containing every nth element from the input list.
    """
    return [S[i::step] for i in range(step)]

# Test the function
print(list_split(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n'], 3))
