from collections import defaultdict, deque

def minPath(grid, k):
    N = len(grid)
    visited = set()
    paths = []

    def dfs(x, y, total, path):
        if total == k:
            paths.append(path)
            return
        if total > k:
            return

        visited.add((x, y))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < N and 0 <= ny < N and (nx, ny) not in visited:
                dfs(nx, ny, total + grid[nx][ny], path + [grid[nx][ny]])
        visited.remove((x, y))

    for i in range(N):
        for j in range(N):
            if (i, j) not in visited:
                dfs(i, j, grid[i][j], [grid[i][j]])

    # Sort the paths lexicographically
    paths.sort(key=lambda x: ''.join(str(i) for i in x))

    # Return the first path that has length k
    return paths[0]
