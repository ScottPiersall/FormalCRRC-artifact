from operator import itemgetter

def sort_counter(dict1):
    sorted_dict = sorted(dict1.items(), key=itemgetter(1), reverse=True)
    return sorted_dict

# Test the function
assert sort_counter({'Math':81, 'Physics':83, 'Chemistry':87})==[('Chemistry', 87), ('Physics', 83), ('Math', 81)]
