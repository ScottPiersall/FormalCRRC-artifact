from operator import lexical_compare

def sort_sublists(input_list):
    return sorted(input_list, key=lambda x: sorted(x, cmp=lexical_compare))

# Test the function
assert sort_sublists((["green", "orange"], ["black", "white"], ["white", "black", "orange"])) == [['green', 'orange'], ['black', 'white'], ['black', 'orange', 'white']]
