from functools import reduce

def get_total_number_of_sequences(m, n):
    sequences = [1]
    for _ in range(n - 1):
        new_sequence = []
        for i in sequences:
            if i * 2 <= m:
                new_sequence.append(i * 2)
                if i * 3 <= m:
                    new_sequence.append(i * 3)
        sequences = new_sequence
    return len(sequences)

assert get_total_number_of_sequences(10, 4) == 4
