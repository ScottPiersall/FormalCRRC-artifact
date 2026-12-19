import math

def round_and_sum(list1):
    rounded_list = [round(num, 2) for num in list1]
    total_sum = sum(rounded_list)
    final_sum = total_sum * len(rounded_list)
    print(final_sum)

# Test the function
assert round_and_sum([22.4, 4.0, -16.22, -9.10, 11.00, -12.22, 14.20, -5.20, 17.50]) == 243
