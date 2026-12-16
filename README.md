# Advent of Code 2026

TL;DR: Advent of Code was fun as usual and gave me some sense of normalcy this year despite having a newborn. The big question was how much or how little to use AI. Is it cheating, or is it a useful tool like an IDE? In the end I think it can be either.

I've done the Advent of Code every year since 2019 and have even gone back and completed the years before that. I do it in a different language each year and try to write a blog post about it:

- [2019: Python](https://medium.com/@danvdk/python-tips-tricks-for-the-advent-of-code-2019-89ec23a595dd)
- [2020: Rust](https://danvdk.medium.com/advent-of-code-2020-this-time-in-rust-7904559e24bc)
- [2021: Go](https://effectivetypescript.com/2022/02/06/advent-of-code-2021-golang/)
- [2022: TypeScript / Deno](https://effectivetypescript.com/2023/04/27/aoc2022/)
- [2023: Zig](https://effectivetypescript.com/2024/07/17/advent2023-zig/)
- [2024: Elixir](https://effectivetypescript.com/2025/11/24/advent2024-elixir/)
- [2025: Haskell](https://github.com/danvk/aoc2025)

I just used Python this year since I have a newborn at home and really didn't have the time to devote to learning a new language like I have in previous years. If I had more time, I'd probably use this as an opportunity to learn more about Lean.

The big question this year was "should I use AI? How?" Eric says using AI is [like asking a friend to go to the gym for you](https://adventofcode.com/2026/about#faq_ai), but I don't think it's so clear. Asking AI to solve the puzzle for you feels lame because you're depriving yourself of the problem solving process, and all the insights along the way.

But is it OK to have AI write test cases for you and help you find bugs, or do mechanical refactors? This feels like part of the standard software developer toolkit at this point. Most people wouldn't consider it cheating to use an IDE, and using AI in these ways seems sensible.

Some parts of programming are a joy and some parts are a slog. The part that brings me the most joy is coming up with ideas / insights about how to solve a problem. This usually doesn't happen while I'm staring at my laptop. (It's often while I'm in the shower!) I get some pleasure from implementing these ideas. I get less pleasure from debugging them or writing unit tests for them. My approach to using AI this year came down to More Joy, Less Slog.

A few salient positive examples:

- On [day 12](https://adventofcode.com/2026/day/12), I had a complete solution but was getting the wrong answer. I figured my next step was to write a function to expand the grid explicitly, solve that, and see if I could reproduce the discrepancy. But it was 7pm and my wife reminded me that if I didn't try to sleep now, the baby might not let us sleep again until 2am. There's nothing interesting about implementing this expansion. So I just had Claude do it. It took one minute, it verified that I could reproduce the discrepancy, and I was able to get some sleep with a clear next step.
- On [day 9](https://adventofcode.com/2026/day/9), I was pretty confident there was a bug in my code to determine which pipes could go in a given cell, and this was making my code run far too slowly. I wasn't that excited about writing a test to confirm the bug and fix it. So I just had Claude do it. My hunch was correct and I had my answer a minute later.
- On [day 7](https://adventofcode.com/2026/day/7), I flailed on part 2 before realizing it was all just linear algebra. I could have written a new solution from scratch, but it seemed like a lot of work to do speculatively, without knowing it would work. So I had Claude do it, it worked, and I had my solution.

And one negative example:

- On [day 10](https://adventofcode.com/2026/day/10), I thought I had a solution (bidirectional search) but I was getting the wrong answer. I thought I might just have a simple bug. It was late, I was tired, and I was out of ideas. So I asked Claude to help me spot it. Sure enough, there was a bug, but it was more of a conceptual one than a simple off-by-one. I hadn't realized that the forward step and backward step weren't simple inverses of one another. So there was a real insight that I missed out on. This felt more like cheating. As it turned out, I didn't really need the backward step at all, a more efficient state representation would have been enough to get me the solution.

A few other thoughts:

- The Advent of Code problems felt relatively hard this year. I don't think this is just because I'm rusty from a year of mostly using AI coding assistants.
- It's interesting to use each year's AoC as a marker of the progress of AI. In [2024](https://effectivetypescript.com/2025/11/24/advent2024-elixir/), the question was whether Eric could craft problems AI would have trouble with. I didn't find GitHub copilot very useful that year. Last year, AI could clearly do it all and Eric ditched the global leaderboard. This year, we've all been using AI assistants so much that it felt novel to write code by hand!
- The twelve day format is good for not ruining Christmas.
- Day 11 was the standout for me this year. The other days were, as is often the case, creative applications of search algorithms.
- Python is always a great choice for AoC.
- It was fun to ask Claude to review my solutions afterwards, see prompt below.

## Day by Day

- Day 1: Straightforward, especially with `collections.Counter.most_common()`.
- Day 2: Modular math in disguise. It's `roygbv`, not `roygbiv` like the rainbow!
- Day 3: This was fun.
  - For part 1, a square is determined by the top left corner and the width, so a triple loop is fine.
  - For part 2, a rotated rectangle is determined by two coordinates on either end of the same side. So a loop over all pairs of trees plus some math to get the other corners works. I thought this would exactly double count but it didn't, so I threw the coordinates in a set and that worked.
- Day 4: Try each length of instruction, interpret each character in the barcode as a constraint. If you get contradictory constraints, that length won't work. You can just ignore `?` characters. It's cute that you get a length this way without knowing what the instructions actually are.
- Day 5: Straightforward application of BFS.
- Day 6: This was kinda cute.
  - Part 1: The corners are easy to find (only two neighbors). The center is the unique point that's the same distance from all the corners.
  - Part 2: You can work out the shortest path between two corners, which gives you an edge. The points on the edge have three neighbors, two of which are on the edge, so the third must be just below them. You can iterate down to get the full grid. Trying each pair of corners gives you all the orientations. I thought this much was cool, I was thrown off by the fact that the grid is randomly translated, too, not just flipped/rotated.
- Day 7: Part 1 is straightforward. Part 2, I spent a lot of time augmenting the set of relationships by inverting relationships, but I kept getting stuck. I eventually realized you could write all the relationships as a linear system of equations. Rewriting that way seemed like a slog, so I just asked Claude to verify that it worked, which it did. I feel OK about this use of Claude. I had the insight myself, it just implemented it.
- Day 8: I made a giant list of ranges in the sequence and where they came from. There wound up being ~14 million of them. Slow but effective. Other people used `isqrt` or triangular numbers.
- Day 9: This was a slog. I found writing the code to figure out exactly which pipes were candidates for a cell to be quite finicky, and writing a "short cycle" detector for part 2 was also a pain. My idea initial idea for part 2 was correct: fill in the grid using part 1, then try all possibilities for random cells and use the part 1 code to fill in the implications. This ran way too slow, though. I thought I needed to be more clever, but eventually I realized I probably just had a bug. My code to determine candidate pipes returned too many. I had Claude verify and fix the bug and got my solution. I felt fine about this use of Claude.
- Day 10:
  - Part 1: The robots are all in separate areas, so you can solve each maze independently using BFS.
  - Part 2: My second input had twelve robots and the obvious generalization blew up for me. I had an insight: I could work forwards from the starts and backwards from the finishes and sqrt the runtime! This didn't produce the right answer, though. I asked Claude to help me find the bug, and it pointed out that "backward from the finishes" wasn't actually the inverse of moving the robots forwards. There are many predecessor states for each finish state. It implemented a correct `unmoves` function that solved the problem for me. But as it turns out, a more efficient state encoding would have made the regular BFS solution work. I didn't feel good about this use of Claude.

### Day 11

I loved this problem! For part 2, I realized you could work backwards from `{2026}` to get a set of inputs that would eventually lead to 2026. Unfortunately, that blew up.

Eventually I came up with something more efficient. My solution is more complex than some of the canonical solutions, but maybe a bit more general. I'm pretty proud of it!

Here are the key insights:

- The program describes a piecewise linear function.
- The number of solutions is way too large to just count. So you have to do something more clever.

My solution has three parts:

- Run the program "forward" on piecewise linear intervals. Whenever there's a condition, you may need to split the interval in two. The bookkeeping was kind of tedious here. You get a 2^N exponential blowup, but not every step has a condition.
- Run the program "backward" from 2026. Whenever there's a condition, you might wind up with two values x that produce f(x) = y. Again, there's an exponential blowup here.
- Combine these two (see below).

The program is just short enough that you can split it in half and run from the start to the middle and the end back to the middle. I wound up with something like 17 million disjoin ranges on which the function was linear and 33 million values that mapped to 2026 starting in the middle.

To go from that to a solution, you need to figure out how many of the intervals contain each of the values. I did something pretty brute force. Each piecewise linear part has domain `[da, db]` and range `[ra, rb]`. Make a big list of tuples, `(ra, +1), (rb + 1, -1)`. Sort them and sum them to get a cumulative tally. Then I was able to do a `O(M*N)` search to get the count for each of the 33M values. This took ~2 minutes to run, it would be much faster with a binary search but that wasn't necessary.

Total runtime was ~6.5 minutes. I was _very_ relieved that my solution was correct!

Apparently the simpler solution is to only work backwards, and track _ranges_ that all map to 2026. A priori, there's no reason that a full range would map to exactly 2026, but in practice the problem is constructed so that's common. This prevents a blowup.

### Day 12

The idea is recursive Dijkstra.

- For each recursive level of each room, starting with the mundane rooms, find all paths from edge -> edge, like top to bottom, left to right, left to other exit on the left, etc.
- On the next level up, your state is (cell x, cell y, side of cell, offset in cell). Each "move" is either:
  - One of the paths across the cell that you found on the previous step (with the cost being whatever distance it was), so something like (2, 2, left, 5) -> (2, 2, right, 5)
  - A step to the next cell over at cost 1, so something like (2, 2, right, 5) -> (3, 2, left, 5) .
- Apply recursively. I had to do a little renumbering to make my state work correctly here.
- Then look for paths from left to right across T at level 8.

This ran really fast, less than 1s in pretty unoptimized Python. This is because the input is degenerate: there's only ever one entrance/exit on each side of each square at any recursive level.

This is a neat algorithm, but it was a little fiddly to get it exactly right. I found expanding the sample grids to levels 1 and 2 and using plain BFS was a good way to get test cases for my fancier algorithm.

## Claude prompts

### Day 7

```
I'm flailing a bit here (`./aoc/day7.py input/day07/input.txt`). I'm thinking this should be reworked to represent the whole thing as a big system of equations. Each relationship in the input encodes two constraints, one for the x coordinate and one for the y coordinate. Change this to represent the whole thing as a matrix and use numpy to solve for "X" (x and y coordinate). That will at least tell whether I'm barking up the right tree. You can blow away all the existing code I have outside the parsing. It will be obsoleted by the numpy equation solving code. If that doesn't work, just tell me, don't tell me why. If there's an insight I'm missing, I'd like to have it myself rather than you having it for me.
```

```
Great. So now: why didn't my previous code work? Was there some relationship it was missing?
```

### Day 9

```
Help me implement the "new idea" at the bottom of @aoc/day9.py . Rather than picking a single cell to explore in step(), try forcing every possibility for every cell, independently. If any cell only has a single possibility, fill that (and its implications) in and keep moving. Wrap the loop over all possible cells in tqdm so I can see if it has a chance of finishing in a reasonable amount of time. Don't offer suggestions about how to optimize the code or solve the puzzle, I want to figure that out myself. I just want your help refactoring.
```

```
That didn't help so I've reverted the change. In `follow`, on @aoc/day9.py  line 175, I had to write `if n in seq` to check for a cycle, rather than `if n == seq[0]`. This surprised me because it meant that there were "improper" cycles, i.e. cycles that had a head before entering the cycle. This shouldn't be possible with the set of pipes in this problem, which always have two sides. There are no "T" junctions. This makes me wonder if `candidates` has a bug, where it incorrectly offers a candidate that would produce a "T" junction. Write some unit test for `candidates` using pytest. You'll have to create a new day9_test.py file. Determine whether there is such a bug. You can run tests wiht `uv run pytest aoc/day9_test.py`. As usual, try to avoid spoilers if there's a big insight you discover in the problem that I've missed. Focus narrowly on what I've asked you to do.
```

```
Great. Put the __main__ guard in day9.py and fix the bug. And change `follow` to only look for "proper" cycles.
```

### Day 10

```
`./aoc/day10.py input/day10/sample1.txt` reports 22 when the AoC puzzle page says it should be 21. It also gets the other sample inputs wrong. I'm really struggling to see where the bug is. The algorithm seems correct, but something must be wrong. Help me spot it.
```

```
Spell out more why moves and unmoves are different. Give me a concrete example. It seems like they should have similar dynamics.
```

### Day 11

```
Add an appropriate header and give me a uv comand line to run @aoc/day11_test.py using pytest.
```

```
I made a __init__.py. Does that simplify the setup?
```

### Day 12

```
Add a function to @day12.py that expands the grid manually at each recursion level (see the adventofcode.com link for details) and finds the shortest path across the maze at each recursion level directly using dijkstra and mundane_neighbors. I want to check whether there's a discrepancy for the recursive solver at smaller grid sizes. I know it matches at recusion level with distance=40, but it diverges from the AoC result at level 8. Don't give me any spoilers, I want to solve this problem myself, I just want you to quickly implement this cross-check for me.
```

```
Compare all of the 25x25 grids, not just T.
```

### Meta

```
I've collected all my stars this year. Look over some of the popular solutions for each day on the Advent of Code subreddit and compare them to mine. Are there any "clever bits" that I missed? For example, my approach to day 9 feels a little roundabout. And the input on day 12 seems degenerate, so maybe there's a more direct solution?
```
