Write a Python function. Standard library only.

def plan(tasks: dict[str, dict], workers: int) -> list[tuple[str, int, int, int]]

tasks: name -> {"dur": int, "deps": [names]}. "deps" can be missing. It can have repeated names.
Return tuples (name, worker, start, end). Workers are 0, 1, 2... Time starts at 0. Sort by start, then worker.

Rules:
1. A task is ready when all its deps have ended.
2. At each time, give ready tasks to free workers while there are both. A worker that ends at t is free at t.
3. First process all tasks that end at time t. Then assign.
4. Ready task order: largest critical path first. If equal, name A to Z.
5. Critical path of a task = its dur + the largest critical path of the tasks that depend on it.
6. Use the free worker with the smallest number.
7. Raise ValueError if workers < 1, dur < 1, or a dep does not exist.
8. Raise ValueError("ciclo") if there is a cycle.
9. Empty tasks: return [].
10. Do not use recursion. A chain of 5000 tasks must take less than 2 seconds. Use heapq.
11. Do not change the input.

Example: plan({"a":{"dur":3},"b":{"dur":2},"c":{"dur":2,"deps":["a"]}}, 2) == [("a",0,0,3),("b",1,0,2),("c",0,3,5)]
