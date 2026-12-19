from unittest import TestCase, assertEqual

class TestMultiplyInt(TestCase):
    def test_multiply_int(self):
        assertEqual(multiply_int(10, 20), 200)

def multiply_int(x, y):
    return x * y
