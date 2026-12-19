from typing import List, Tuple

def get_row(lst: List[List[int]], x: int) -> List[Tuple[int, int]]:
    result = []
    for i, row in enumerate(lst):
        for j, val in enumerate(row):
            if val == x:
                result.append((i, len(lst) - 1 - j))
    result.sort(key=lambda x: x[0])
    for i in range(len(result)):
        for j in range(i, len(result)):
            if result[i][1] == result[j][1] and result[i][0] > result[j][0]:
                result[i], result[j] = result[j], result[i]
    return result
