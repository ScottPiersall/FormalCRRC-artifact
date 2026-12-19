from collections import OrderedDict

def unique_product(list_data):
    unique_numbers = OrderedDict()
    product = 1

    for number in list_data:
        if number not in unique_numbers:
            unique_numbers[number] = True
            product *= number

    return product
