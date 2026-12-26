"""Original coding problems. The tests run in the browser and are the only thing that decides "solved"."""

from typing import Literal, NamedTuple


class Problem(NamedTuple):
    title: str
    difficulty: Literal["Easy", "Medium", "Hard"]
    topic: str
    signature: str  # the first line of the solution
    statement: str
    tests: list[tuple[list, object]]  # (arguments, expected result)
    hints: list[str]  # used in demo mode, from gentle to direct
    examples: int = 2  # how many tests are shown in the statement

    @property
    def function(self) -> str:
        return self.signature.removeprefix("def ").split("(")[0]


PROBLEMS: dict[str, Problem] = {
    "returning-player": Problem(
        "Returning player",
        "Easy",
        "Hash sets",
        "def returning_player(ids):",
        "A game server writes a player's id to a list every time someone logs in. Return the first id that logs in "
        "for the second time, or -1 if everybody logged in only once.\n\n"
        "'First' means the earliest second login, not the smallest id.",
        [
            ([[7, 3, 5, 3, 7]], 3),
            ([[1, 2, 3]], -1),
            ([[]], -1),
            ([[4, 4]], 4),
            ([[9, 1, 2, 9, 1]], 9),
            ([[5, 6, 6, 5, 5]], 6),
            ([[0, -2, 8, -2, 0]], -2),
        ],
        [
            "What do you need to remember about the ids you have already seen?",
            "Checking a list for every id is slow. Which structure answers 'have I seen this?' at once?",
            "Go through the ids once with a set. The first id that is already in the set is your answer.",
        ],
    ),
    "win-streak": Problem(
        "Longest win streak",
        "Easy",
        "Strings",
        "def longest_streak(results):",
        "A season is written as a string, where 'W' is a win, 'L' is a loss and 'D' is a draw. "
        "Return the length of the longest run of wins in a row.",
        [
            (["WWLWWWD"], 3),
            (["LLDL"], 0),
            ([""], 0),
            (["W"], 1),
            (["WWWW"], 4),
            (["WDWDWW"], 2),
            (["LWWLWWWWL"], 4),
        ],
        [
            "Which two numbers do you need while you read the string from left to right?",
            "What happens to the current run when you meet a loss or a draw?",
            "Keep the current run and the best run. Update the best one after every win.",
        ],
    ),
    "cargo-pair": Problem(
        "Cargo pair",
        "Easy",
        "Hash maps",
        "def cargo_pair(weights, capacity):",
        "A drone carries exactly two boxes and must be full. Given the weights of the boxes, return the positions "
        "[i, j] of two different boxes, with i < j, whose weights add up to the capacity.\n\n"
        "At most one such pair exists. Return an empty list if there is none.",
        [
            ([[4, 9, 2, 6], 8], [2, 3]),
            ([[5, 1], 10], []),
            ([[5, 5], 10], [0, 1]),
            ([[], 3], []),
            ([[1, 2, 3, 11], 14], [2, 3]),
            ([[8, 3, 1, 7], 15], [0, 3]),
            ([[0, 4, 9, 0], 0], [0, 3]),
        ],
        [
            "If you hold one box, what exactly should the other one weigh?",
            "Trying every pair works. Can you find the missing weight without a second loop?",
            "Store weight -> position in a dictionary while you go, and look up capacity minus the current weight.",
        ],
    ),
    "mirror-name": Problem(
        "Mirror nickname",
        "Easy",
        "Two pointers",
        "def is_mirror(name):",
        "A nickname is a mirror if it reads the same in both directions. Ignore the case of letters and every "
        "character that is not a letter or a digit. A nickname with nothing left counts as a mirror.",
        [
            (["Ab-bA!"], True),
            (["player1"], False),
            ([""], True),
            (["__"], True),
            (["1 Lol 1"], True),
            (["12"], False),
            (["Never odd, or even"], True),
        ],
        [
            "Which characters matter here, and how do you get rid of the others?",
            "Python strings can tell you whether a character is a letter or a digit.",
            "Build a clean lower-case version, then compare it with its reverse, or walk from both ends.",
        ],
    ),
    "merge-stacks": Problem(
        "Merge item stacks",
        "Easy",
        "Hash maps",
        "def merge_stacks(stacks):",
        "An inventory is a list of [name, amount] pairs, and the same item can appear several times. "
        "Return one pair per item with the total amount, sorted by name. Leave out items whose total is 0.",
        [
            ([[["potion", 2], ["arrow", 5], ["potion", 1]]], [["arrow", 5], ["potion", 3]]),
            ([[["gem", 0]]], []),
            ([[]], []),
            ([[["b", 1], ["a", 1]]], [["a", 1], ["b", 1]]),
            ([[["key", 3], ["key", -3], ["map", 1]]], [["map", 1]]),
            ([[["x", 1], ["x", 1], ["x", 1]]], [["x", 3]]),
        ],
        [
            "How would you count this by hand with a sheet of paper?",
            "A dictionary can hold the running total for each name.",
            "Add up the totals first. Then sort the names and keep those with a total that is not 0.",
        ],
    ),
    "balanced-script": Problem(
        "Balanced script",
        "Easy",
        "Stacks",
        "def is_balanced(script):",
        "A dialogue script uses the brackets (), [] and {}. Return True if every bracket is closed by the right "
        "type in the right order. Ignore all other characters.",
        [
            (["say(hello[name])"], True),
            (["(]"], False),
            ([""], True),
            (["{[()()]}"], True),
            (["(("], False),
            ([")("], False),
            (["[a(b]c)"], False),
        ],
        [
            "When you meet a closing bracket, which opening bracket must it match?",
            "It is always the most recent one that is still open. Which structure gives you the latest item first?",
            "Push opening brackets on a stack. For a closing one, pop and compare. The stack must end up empty.",
        ],
    ),
    "playlist-run": Problem(
        "Playlist without repeats",
        "Medium",
        "Sliding window",
        "def longest_unique(tracks):",
        "Given a list of track ids in the order they were played, return the length of the longest stretch of "
        "neighbouring tracks in which no track repeats.",
        [
            ([[1, 2, 3, 2, 4]], 3),
            ([[5, 5, 5]], 1),
            ([[]], 0),
            ([[1, 2, 3, 4]], 4),
            ([[1, 2, 1, 3, 4, 2]], 4),
            ([[3, 1, 2, 2, 1, 3, 4]], 4),
            ([[1, 2, 2, 1]], 2),
        ],
        [
            "Imagine a window over the list. When may it grow, and when must it shrink?",
            "When a track repeats, the window has to start after its previous position.",
            "Remember the last position of every track. Move the start with max(start, last position + 1).",
        ],
    ),
    "match-servers": Problem(
        "Match servers",
        "Medium",
        "Intervals",
        "def servers_needed(matches):",
        "Each match is [start, end] and needs its own server from start until end. A server is free again at the "
        "moment a match ends, so [1, 3] and [3, 5] can share one. Return the smallest number of servers needed.",
        [
            ([[[1, 4], [2, 5], [6, 8]]], 2),
            ([[[1, 3], [3, 5]]], 1),
            ([[]], 0),
            ([[[0, 10], [1, 2], [2, 3], [3, 4]]], 2),
            ([[[5, 6], [5, 6], [5, 6]]], 3),
            ([[[4, 9], [1, 5], [8, 12], [5, 8]]], 2),
        ],
        [
            "At which moments does the number of running matches change?",
            "Sort the starts and the ends. What do you do when a start and an end are equal?",
            "Walk through both sorted lists: a start adds a server, an end that is not later than it frees one first.",
        ],
    ),
    "maze-exit": Problem(
        "Shortest way out",
        "Medium",
        "Graphs, BFS",
        "def shortest_exit(maze):",
        "A maze is a list of equally long strings, where '.' is a free cell and '#' is a wall. You start in the "
        "top left cell and move up, down, left or right. Return the smallest number of steps to the bottom right "
        "cell, or -1 if you cannot reach it. The start or the exit can be a wall.",
        [
            ([["..", ".."]], 2),
            ([[".#", "#."]], -1),
            ([["."]], 0),
            ([["#"]], -1),
            ([["...", ".#.", "..."]], 4),
            ([[".#...", ".#.#.", "...#."]], 10),
            ([["..#", "..."]], 3),
        ],
        [
            "Which search visits all cells at distance 1 first, then all at distance 2?",
            "Use breadth-first search with a queue. When exactly do you mark a cell as visited?",
            "Put (row, column, steps) in a deque, mark cells when you add them, and stop at the bottom right cell.",
        ],
    ),
    "chat-words": Problem(
        "Top chat words",
        "Medium",
        "Sorting, heaps",
        "def top_words(words, k):",
        "Return the k most frequent words from a game chat, the most frequent first. If two words are equally "
        "frequent, the one that comes first in the alphabet wins. If there are fewer than k different words, "
        "return all of them.",
        [
            ([["gg", "hi", "gg", "wp", "hi", "gg"], 2], ["gg", "hi"]),
            ([["b", "a"], 1], ["a"]),
            ([[], 3], []),
            ([["x", "y"], 5], ["x", "y"]),
            ([["go", "no", "go", "no", "ok"], 2], ["go", "no"]),
            ([["c", "c", "b", "b", "a"], 3], ["b", "c", "a"]),
            ([["a"], 0], []),
        ],
        [
            "Split it into two steps: counting, and ordering.",
            "How can one sort key say 'high count first, then the alphabet'?",
            "Sort the different words by the key (-count, word) and take the first k.",
        ],
    ),
    "daily-quests": Problem(
        "Quests with a rest day",
        "Medium",
        "Dynamic programming",
        "def best_quests(rewards):",
        "Day i offers one quest with rewards[i] coins. After a quest you must rest on the next day. "
        "Return the largest number of coins you can collect. Rewards are never negative.",
        [
            ([[3, 5, 4]], 7),
            ([[2, 9, 2]], 9),
            ([[]], 0),
            ([[8]], 8),
            ([[5, 1, 1, 5]], 10),
            ([[4, 4, 4, 4, 4]], 12),
            ([[2, 7, 9, 3, 1]], 12),
        ],
        [
            "On each day you have only two choices. What does each one lead to?",
            "The best result up to today depends on the best up to yesterday and up to the day before.",
            "best(i) = max(best(i - 1), best(i - 2) + rewards[i]). Two variables are enough.",
        ],
    ),
    "download-speed": Problem(
        "Slowest good download",
        "Medium",
        "Binary search",
        "def min_speed(files, hours):",
        "You download files of given sizes (whole GB). In one hour you load up to 'speed' GB of a single file, and "
        "you do not start another file in the same hour. Return the smallest whole speed that finishes all files "
        "within the given hours. There are always at least as many hours as files, and at least one file.",
        [
            ([[3, 6, 7], 6], 3),
            ([[10], 5], 2),
            ([[10], 1], 10),
            ([[1, 1, 1], 3], 1),
            ([[30, 11, 23, 4, 20], 5], 30),
            ([[30, 11, 23, 4, 20], 6], 23),
            ([[5, 5], 100], 1),
        ],
        [
            "For one fixed speed, how do you compute the hours you need?",
            "If a speed is enough, every higher speed is enough too. What does that allow you to do?",
            "Binary search the speed between 1 and the largest file, rounding hours up for each file.",
        ],
    ),
    "tech-tree": Problem(
        "Tech tree",
        "Hard",
        "Topological sort",
        "def research_order(count, needs):",
        "A strategy game has technologies 0 to count - 1. A pair [a, b] in needs means that b must be researched "
        "before a. Return an order that respects every pair. If several are possible, return the one that is "
        "smallest from left to right, so always pick the smallest number that is available. "
        "Return an empty list if no order exists.",
        [
            ([3, [[0, 2]]], [1, 2, 0]),
            ([2, [[0, 1], [1, 0]]], []),
            ([1, []], [0]),
            ([4, []], [0, 1, 2, 3]),
            ([4, [[1, 3], [2, 1], [0, 2]]], [3, 1, 2, 0]),
            ([5, [[0, 4], [1, 4], [2, 0]]], [3, 4, 0, 1, 2]),
            ([3, [[1, 1]]], []),
        ],
        [
            "Which technologies can you research at the very beginning?",
            "Count the open requirements of each technology. What changes when you finish one?",
            "Keep the available ones in a heap. Pop the smallest, lower the counts of those that need it, repeat.",
        ],
    ),
    "typo-distance": Problem(
        "Typo distance",
        "Hard",
        "Dynamic programming",
        "def typo_distance(typed, wanted):",
        "A game suggests commands when a player makes a typo. Return the smallest number of changes that turns the "
        "typed text into the wanted one. One change inserts, deletes or replaces a single character.",
        [
            (["atack", "attack"], 1),
            (["heal", "help"], 2),
            (["", "run"], 3),
            (["jump", "jump"], 0),
            (["sword", ""], 5),
            (["kitten", "sitting"], 3),
            (["ab", "ba"], 2),
        ],
        [
            "Compare the last characters. What are your options when they differ?",
            "The answer for two texts depends on the answers for slightly shorter texts.",
            "Fill a table where cell (i, j) is the distance between the first i and the first j characters.",
        ],
    ),
    "log-window": Problem(
        "Smallest log window",
        "Hard",
        "Sliding window",
        "def smallest_window(log, needed):",
        "A log is a list of event names. Return the length of the shortest stretch of neighbouring events that "
        "contains everything in needed. If a name appears twice in needed, the stretch must contain it twice. "
        "Return 0 if needed is empty and -1 if there is no such stretch.",
        [
            ([["a", "b", "x", "a", "c", "b"], ["a", "b", "c"]], 3),
            ([["a", "b"], ["a", "a"]], -1),
            ([["a"], []], 0),
            ([[], ["a"]], -1),
            ([["a", "x", "a", "a"], ["a", "a"]], 2),
            ([["b", "a", "x", "x", "a", "b", "b"], ["b", "b", "a"]], 3),
            ([["q"], ["q"]], 1),
        ],
        [
            "Grow a window until it has everything. What can you try after that?",
            "Once the window is complete, move its left side as long as it stays complete.",
            "Count what is still missing. Adding an event lowers the count, and removing a needed one raises it.",
        ],
    ),
}
