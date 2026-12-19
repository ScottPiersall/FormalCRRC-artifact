import functools

def reverse_string_list(stringlist):
    return list(functools.reduce(lambda x, y: [item[::-1] if isinstance(item, str) else item for item in zip(x, y)],
                                 enumerate(stringlist)))

# Test the function
assert reverse_string_list(['Red', 'Green', 'Blue', 'White', 'Black']) == ['deR', 'neerG', 'eulB', 'etihW', 'kcalB']
