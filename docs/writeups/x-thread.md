1/12 If you had to rebuild a calculator from one operator and the number 1, which key would you put back first? π? i? We built a Gödel-numbered map of formulas and let compression pick. Its first choice was a key I’ve never seen on a calculator.

2/12 The operator, studied by A. Odrzywołek, is E(a,b) = exp(a) − Log(b). Try pressing it on 1 and 1. You get e. Press it on x and 1 and you get exp(x). One constant in the language. Variables are sockets where inputs go.

3/12 We borrowed an idea from Gödel. Give each expression an integer you can decode. In our registry, address 0 opens the leaf 1. Address 2 opens E(1,1), which evaluates to e. Address 46 opens E(x,1). You can recover the recipe even if nobody has named it.

4/12 Our first bounded sweep put 3,540 representatives on the map. Only 11 had reference names. Two recipes can land on the same value, so we look for matches with numerical probes and use Lean to prove particular identities on their stated domains.

5/12 Back to the missing key. Across 53 certified constructions, the first one compression picked was E(1,E(a,1)). On real inputs that’s e − a. The fragment occurred 1,706 times. Two operations you repeat that often earn a key before plenty of famous constants do.

6/12 Let each new key use the ones already learned. After 20 keys, those 53 constructions went from 11,413 written tokens to 918, definitions included. Restrict the exercise to smaller constructions and familiar keys emerge too, including 2, −1, subtraction and division.

7/12 Now switch the job from compressing yesterday’s formulas to finding tomorrow’s. Give me i. We have a checked 33-operation recipe for it, built entirely from 1. A search can spend one leaf on i, then expand it back to the same tree with the same Gödel number.

8/12 What does i buy? Take a construction for cosh. Feed it i·x and you get cos(x). The repo builds sine from −i·sinh(i·x) too. Once multiplication and the hyperbolic functions are on the map, an imaginary input takes you into trigonometry.

9/12 I’d give π a key for a different job. Its checked recipe takes 48 operations. The repo already reuses it for the Gaussian exp(−πx²) and the π/2 in arccos. We can point to the callers today. Measuring how much faster a π key makes search is still ahead.

10/12 There’s an even less obvious key hiding inside both recipes. An 11-operation tree gives −πi. Divide by −2 and exponentiate to reach i. Divide −πi by −i to reach π. If you want both landmarks, the intermediate may deserve a key of its own.

11/12 Can a model navigate the map? Given eight values of an unseen function, a tree encoder put a numerical match at a median of 34 candidates, versus 175,718 in size order. Both ranked the same 862,118 trees. The address lets us look up the answer and inspect every branch.

12/12 The experiment I want next is a keyboard playoff. Give equal search budgets to i, π, −πi and the learned fragments. Hide some trig, Fourier and arithmetic targets. Count what each keyboard reaches. Which key would you bet on once its own definition has to earn its keep?
