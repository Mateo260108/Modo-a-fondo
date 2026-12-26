Write a Python function. Standard library only. Do not import sys or os.

def game_value(n: int, edges: list[tuple[int, int]]) -> int

There is a graph with vertices 0 to n-1. Vertex 0 is the ground. edges is a list of pairs (u, v). The same pair can be in the list many times: these are different edges. An edge can go from a vertex to itself: (u, u).

Two players take turns. In a turn, the player removes one edge. After that, all edges that are no longer connected to vertex 0 by any path also disappear. A player who cannot move loses. Edges that are not connected to vertex 0 at the start disappear before the game starts.

Return the Grundy number (nim value) of the start position: the smallest integer >= 0 that is not the Grundy number of any position you can reach in one turn. A position with no edges has Grundy number 0.

Rules:
1. n >= 1. edges can be empty.
2. Limits: n up to 100000, up to 200000 edges. It must take less than 20 seconds. Trying all positions is too slow: you need a formula for the graph.
3. The graph can be a path with 100000 vertices. Do not use recursion.
4. Do not change edges.

Examples: game_value(2, [(0, 1)]) == 1. game_value(3, [(0, 1), (1, 2)]) == 2. game_value(2, [(0, 1), (0, 1)]) == 0. game_value(3, [(0, 1), (0, 2)]) == 0. game_value(1, [(0, 0)]) == 1. game_value(3, [(0, 1), (1, 2), (2, 0)]) == 1.
