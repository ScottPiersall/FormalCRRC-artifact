import unittest

def vowels_count(s):
    """Counts the number of vowels in a given string.
    Vowels are 'a', 'e', 'i', 'o', 'u', and 'y' at the end of the string.

    Example:
    >>> vowels_count("abcde")
    2
    >>> vowels_count("ACEDY")
    3
    """
    vowels = set("aeiouy")
    count = 0
    for char in s:
        if char.lower() in vowels:
            count += 1
    if s and s[-1].lower() == "y":
        count += 1
    return count

class TestVowelsCount(unittest.TestCase):
    FIX = """
    Add more test cases.
    """

    def test_vowels_count(self):
        self.assertEqual(vowels_count("abcde"), 2)
        self.assertEqual(vowels_count("ACEDY"), 3)
        self.assertEqual(vowels_count("hello"), 2)
        self.assertEqual(vowels_count("Python"), 1)
        self.assertEqual(vowels_count("Y"), 1)
        self.assertEqual(vowels_count(""), 0)

if __name__ == "__main__":
    unittest.main()
