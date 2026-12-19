from functools import reduce
from operator import mul
import unittest

def max_Product(arr):
    # Sort the array in descending order
    arr.sort(reverse=True)

    # If the array has only one element, return that element as the maximum product pair
    if len(arr) == 1:
        return arr[0], 1

    # Find the second smallest and second largest elements
    second_smallest = arr[1]
    second_largest = arr[0] * arr[1]

    # Iterate through the array and update second_smallest and second_largest if needed
    for num in arr[2:]:
        if num < second_smallest:
            second_smallest = num
        elif num > second_largest:
            second_largest = num * second_smallest

    return second_largest, second_smallest

class TestMaxProduct(unittest.TestCase):
    def test_max_product(self):
        self.assertEqual(max_Product([1,2,3,4,7,0,8,4]), (7,8))
        self.assertEqual(max_Product([-1,-2,-3,-4,-7,-8,-9,-10]), (-7,-8))
        self.assertEqual(max_Product([0]), (0, 1))
        self.assertEqual(max_Product([1]), (1, 1))

if __name__ == "__main__":
    unittest.main()
