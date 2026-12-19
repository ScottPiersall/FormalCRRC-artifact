from math import pow, sqrt

def armstrong_number(number):
    if number < 0:
        return False
    number_str = str(number)
    number_len = len(number_str)
    number_sum = sum([pow(int(digit), number_len) for digit in number_str])
    return number == number_sum

assert armstrong_number(153) == True
