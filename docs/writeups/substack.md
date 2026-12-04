# If you could give mathematics one more key

*We started a map with one operator and the number 1. Gödel gave us a way to address every formula we could write. Choosing which addresses deserve names turned out to be its own experiment.*

The first three entries I’d show you in our registry are 0, 2 and 46. Open 0 and you find the number 1. Open 2 and you find a tiny recipe that makes e. Open 46 and you find a function waiting for an input, ready to raise e to whatever power you give it.

Now imagine building a calculator from this registry. You’re allowed to engrave a key for any recipe you like. The next person can press it in one stroke, and anyone curious about what’s inside can take it apart all the way down to the original pieces. Which key would you make first?

I would have said π. After looking at what our formulas actually spend their time spelling out, I’d want to know where we were going.

## How an address becomes a place on the map

Our starting material at Kartar AI Labs is an operator studied by A. Odrzywołek. It takes two inputs and returns E(a,b) = exp(a) − Log(b). The only constant you get for free is 1. To write a function you can also leave a socket, x, for the eventual input. Since Log(1) is zero, E(1,1) gives e and E(x,1) gives exp(x). That accounts for addresses 2 and 46.

Gödel’s idea was to encode formal expressions as integers. We use our own numbering for these little trees. It records where the expression branches and which leaves sit at the ends. Decode the integer and you get every instruction back in order. This lets us keep a recipe long before we recognize what it makes. Of the 3,540 representatives in our first bounded survey, 3,529 had no reference name attached. Some might be familiar functions in inconvenient handwriting. The registry gives us a way to return to them.

The mathematics comes in when we connect two addresses. Two trees can look different and compute the same function. Trying them on a handful of inputs gives us a lead. A proof can tell us precisely where the connection holds. The word *where* matters here. A logarithm that undoes an exponential on the real line can lose a whole turn when you move into the complex plane.

## The key the machine would keep

We took 53 certified constructions and charged one token for every operator or leaf we had to write. Then we allowed a learner to invent keys. It could cut out a recurring fragment, leave a hole for an argument, and give the fragment a name. The definitions went on the bill too.

Its first purchase was **E(1,E(a,1))**. For a real input, the inner press produces exp(a), the outer press takes its logarithm and subtracts it from e. You get e − a. I’ve never wanted a dedicated “subtract from e” button in my life. Our corpus had 1,706 uses for it.

The second key could use the first. By the twentieth, the bill for those same constructions had fallen from 11,413 written tokens to 918, including the little dictionary needed to read them. Change the reading list and the keyboard changes. On the 49 shorter constructions the learner also picked out patterns for 2, −1, subtraction and division. I’d give a machine doing everyday arithmetic a chance to learn those keys before designing its keyboard for it.

## The key I’d take into trigonometry

For that trip I’d pack **i**. We have a 33-operation construction of the imaginary unit from 1, checked in Lean. The search engine already accepts i as a single leaf. When the Gödel encoder encounters it, it unfolds the definition. The convenient spelling and the longhand recipe lead to the same address.

Here’s the payoff I can picture. Suppose your map already has a route to cosh. Multiply the input by i and send it down that route. Out comes cos(x). Start with sinh instead and multiply its output by −i, and you get sin(x). A constant that sounds like a destination in a first course on complex numbers becomes a way to travel between two families of functions.

For a different trip I’d take **π**. Its checked construction costs 48 operations written as a tree, or 28 gates if repeated pieces are stored once. Look at who already uses it. The Gaussian needs π in exp(−πx²). The arccos construction needs the quarter-turn angle π/2. These are places where a π key would have a job on day one. We have the reusable formula. We still need the head-to-head search experiment to put a number on the advantage.

My favorite candidate is hiding one stop earlier. Both recipes pass through **−πi**, which the repo builds in eleven operations. Divide it by −2, exponentiate, and you reach i. Divide the same intermediate by −i and you reach π. Knowing those two destinations share a stretch of road changes the question I’d ask of the map. How many other useful junctions have we filed away under numbers nobody remembers?

## What I’d put on the next keyboard

I’d keep the learned fragments for cheap everyday writing, take i into the complex-function search, and try π and −πi side by side on problems involving angles and phase. Then I’d put a hundred guesses on the counter and hide the answers. How many unfamiliar functions could each keyboard reconstruct before the guesses ran out?

We already know the order of the guesses matters. On one held-out set, trying formulas by size took a median of 175,718 candidates to find a numerical match. A model that read the branches of the same trees brought that down to 34. That result gives us a baseline for the keyboard experiment. What I want to know now is whether naming the right piece lets the search reach something it otherwise misses altogether.

If I had only one new key to try tomorrow, I’d take −πi into that experiment. The compression learner has already made a persuasive case for its peculiar little e − a button. I’d like to give the junction a turn.
