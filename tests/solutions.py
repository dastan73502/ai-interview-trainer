"""Reference solutions. They check the problems' own tests and are never sent to the browser."""

import heapq
from collections import Counter, deque


def returning_player(ids):
    seen = set()
    for player in ids:
        if player in seen:
            return player
        seen.add(player)
    return -1


def longest_streak(results):
    best = run = 0
    for result in results:
        run = run + 1 if result == "W" else 0
        best = max(best, run)
    return best


def cargo_pair(weights, capacity):
    seen = {}
    for j, weight in enumerate(weights):
        if capacity - weight in seen:
            return [seen[capacity - weight], j]
        seen[weight] = j
    return []


def is_mirror(name):
    clean = [c.lower() for c in name if c.isalnum()]
    return clean == clean[::-1]


def merge_stacks(stacks):
    totals = Counter()
    for name, amount in stacks:
        totals[name] += amount
    return [[name, totals[name]] for name in sorted(totals) if totals[name]]


def is_balanced(script):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for char in script:
        if char in "([{":
            stack.append(char)
        elif char in pairs and (not stack or stack.pop() != pairs[char]):
            return False
    return not stack


def longest_unique(tracks):
    last, start, best = {}, 0, 0
    for i, track in enumerate(tracks):
        start = max(start, last.get(track, -1) + 1)
        last[track] = i
        best = max(best, i - start + 1)
    return best


def servers_needed(matches):
    ends, best = [], 0
    for start, end in sorted(matches):
        while ends and ends[0] <= start:
            heapq.heappop(ends)
        heapq.heappush(ends, end)
        best = max(best, len(ends))
    return best


def shortest_exit(maze):
    rows, cols = len(maze), len(maze[0])
    if maze[0][0] == "#":
        return -1
    queue, seen = deque([(0, 0, 0)]), {(0, 0)}
    while queue:
        r, c, steps = queue.popleft()
        if (r, c) == (rows - 1, cols - 1):
            return steps
        for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= y < rows and 0 <= x < cols and maze[y][x] == "." and (y, x) not in seen:
                seen.add((y, x))
                queue.append((y, x, steps + 1))
    return -1


def top_words(words, k):
    counts = Counter(words)
    return sorted(counts, key=lambda word: (-counts[word], word))[:k]


def best_quests(rewards):
    before, best = 0, 0
    for reward in rewards:
        before, best = best, max(best, before + reward)
    return best


def min_speed(files, hours):
    low, high = 1, max(files)
    while low < high:
        speed = (low + high) // 2
        if sum(-(-size // speed) for size in files) <= hours:
            high = speed
        else:
            low = speed + 1
    return low


def research_order(count, needs):
    open_needs, unlocks = [0] * count, [[] for _ in range(count)]
    for a, b in needs:
        open_needs[a] += 1
        unlocks[b].append(a)
    ready, order = [i for i in range(count) if not open_needs[i]], []
    while ready:
        item = heapq.heappop(ready)
        order.append(item)
        for other in unlocks[item]:
            open_needs[other] -= 1
            if not open_needs[other]:
                heapq.heappush(ready, other)
    return order if len(order) == count else []


def typo_distance(typed, wanted):
    row = list(range(len(wanted) + 1))
    for i, a in enumerate(typed, 1):
        previous, row = row, [i]
        for j, b in enumerate(wanted, 1):
            row.append(min(previous[j] + 1, row[-1] + 1, previous[j - 1] + (a != b)))
    return row[-1]


def smallest_window(log, needed):
    if not needed:
        return 0
    missing, left, best = Counter(needed), 0, None
    for right, event in enumerate(log):
        missing[event] -= 1
        while all(count <= 0 for count in missing.values()):
            best = min(best or len(log), right - left + 1)
            missing[log[left]] += 1
            left += 1
    return best or -1
