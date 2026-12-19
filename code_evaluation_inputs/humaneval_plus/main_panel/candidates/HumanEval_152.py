from typing import List

def compare(game: List[int], guess: List[int]) -> List[int]:
    """
    Determine if a person correctly guessed the results of a number of matches.
    Return an array of the same length denoting how far off each guess was.
    If they have guessed correctly, the value is 0, and if not, the value is the absolute difference between the guess and the score.
    """

    if len(game) != len(guess):
        raise ValueError("Both arrays must have the same length.")

    result = [abs(game[i] - guess[i]) for i in range(len(game))]
    return result
