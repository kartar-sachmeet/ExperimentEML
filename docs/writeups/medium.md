# Building a Gödel-numbered map of mathematics, one reusable key at a time

*Every formula gets an address. A few earn a shortcut. Here’s how to choose between an arithmetic fragment, i, π and the intermediate that builds them both.*

In the ExperimentEML registry, looking up integer 46 returns the tree `E(x,1)`. Evaluate that tree at x = 0 and you get 1. Evaluate it at x = 1 and you get e. Decode 46 a second time and you recover precisely the same instructions. Those two operations, decoding and evaluating, are the starting point for a map a machine can actually use.

The primitive, studied by A. Odrzywołek, is **E(a,b) = exp(a) − Log(b)**. Constants start from the leaf 1. Variables such as x and y supply inputs to functions. Since Log(1) = 0, the tree at address 46 computes exp(x). Even e has a recipe, E(1,1), stored at address 2. We can give any longer recipe a short name and let future searches use it as a key. The engineering question is which names justify the larger vocabulary.

## Assign an address before trying to assign a meaning

The repo borrows Gödel’s technique of numbering syntax. Its encoder recursively pairs the left and right subtree shapes, encodes the ordered leaf labels, then pairs the two integers. The decoder reverses those steps. A search can send another process an ID and the recipient can reconstruct the expression without trusting a floating-point value or a human-readable label.

A bounded sweep enumerated 3,873 trees. Grouping them by numerical signatures left 3,540 representatives for the SQLite registry. Only eleven matched the named reference set. Distinct trees retain distinct structural encodings even if they agree on every test input. A proved identity can then connect two different addresses on its stated domain. This distinction matters the moment a simplifier tries to replace Log(exp(x)) by x. At x = 2πi the left side is zero.

## Choose a key by the work it buys

There are two practical questions here. Which key saves the most writing on formulas already in hand? Which key helps a bounded search reach a useful family of new formulas? The repo has a measured answer to the first and concrete candidates for the second.

| Key I’d try | Evidence in the repo | Where I’d spend it |
|---|---|---|
| E(1,E(a,1)) | First greedy choice across 53 certified constructions, with 1,706 uses. Computes e − a for real a. | Compress a library with a similar mix of formulas. |
| 2, −1 and arithmetic fragments | A separate run on 49 shorter constructions selected these constants and patterns for subtraction and division. | Build a general arithmetic vocabulary while keeping each operation’s domain explicit. |
| i | A Lean-checked 33-operation tree is already exposed as a macro leaf. | Reuse a hyperbolic function at an imaginary argument to construct a trigonometric function. |
| π | A Lean-checked 48-operation tree uses 28 distinct gates with sharing. The Gaussian and inverse-trig constructions call it. | Try π as a search key for angle and Fourier targets. |
| −πi | The same 11-operation tree occurs on the construction paths to both i and π. | Test whether a common intermediate serves a mixed complex-function workload better than either endpoint. |

The last three rows illustrate why raw definition length gives only part of the answer. A π key can hide 48 written operations each time that exact tree appears. A circuit evaluator may already share all 28 distinct gates across many callers. The text can get shorter while execution does the same amount of arithmetic.

## Follow one route from 1 to a Gaussian

The implementations in `eml/compact.py` and `eml/ladder.py` give the map an unusually concrete itinerary. The project builds −1 in eight operations from 1. Applying its three-operation logarithm construction there yields −πi. The sign is worth inspecting. This particular construction takes the lower value at the cut, and substituting the usual principal Log(−1) would flip it.

From that common intermediate, the two branches are short enough to read in ordinary notation. Each arithmetic symbol below abbreviates its own E-tree.

- Divide −πi by −2 and exponentiate. The result is i. Use it in cosh(i·x) to obtain cos(x).
- Divide −πi by 2 and exponentiate to obtain −i. Now divide the original −πi by −i to obtain π. Use it in exp(−πx²) to build the Gaussian used in the repo’s Fourier example.

For i the infrastructure already implements the full shortcut. The miner can count it as one leaf, while the Gödel encoder expands it before assigning an ID. For π there is a certified construction and callers in the compiler. Promoting it to the same kind of mining token is a proposed comparison. A rule that names its expansion and its domain lets both spellings coexist without losing the route from 1.

## Measure the payoff on the right task

For compression the repo learns fragments with argument slots, counts the tokens they save, charges for each definition, and repeats on the rewritten corpus. Later fragments can call earlier ones. Twenty learned keys took the 53 constructions from **11,413 tokens to 918**, definitions included. That result measures a dictionary fitted to those constructions. It gives a new corpus a concrete baseline to beat.

For search I’d compare five keyboards on the same held-out targets. Start with the base language, then try i alone, π alone, −πi alone, and a dictionary of fragments learned on training trees. Include arithmetic, trigonometric and Fourier targets, with each family scored separately. Give every keyboard the same candidate budget, expand answers to pure E-trees, and check them against the same inputs and domain conditions. Report the fraction of targets reached, candidates tried, wall time, and expanded size. An extra token makes a useful route shorter and also gives the search another branch to explore.

There is already a navigation benchmark to build on. Given eight function values and a fixed catalogue of 862,118 candidates, a compositional tree encoder placed a numerical match at a median of 34 candidate checks on larger held-out functions. Size-first order took 175,718. The experiment changed the ranking while holding the catalogue fixed. The keyboard comparison would change what the search can write in a single step. Its most interesting outcome would be a target that first comes within reach when the machine gets to reuse a particular piece of mathematics.
