"""Write cellvec45.txt: random + boundary (a, b) word pairs and model45 results for cellbench45."""
import random, sys
from multiprocessing import Pool
import model45 as M


def job(p):
    r, g, o, u = M.eml45(*p)
    return f"{p[0]:x} {p[1]:x} {r:x} {g} {o} {u}"


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
    rng = random.Random(4545)
    pairs = []
    for _ in range(n):
        a = M._rand_word(rng)
        b = M._rand_word(rng)
        if rng.random() < 0.8:
            b &= (1 << 44) - 1            # mostly positive b; 20% exercise the domain path
        pairs.append((a, b))
    bw = M.boundary_words()
    pairs += [(w, M.to45(1)) for w in bw] + [(M.to45(0), w) for w in bw] + [(rng.choice(bw), w) for w in bw]
    pairs += [(w, rng.choice(bw)) for w in bw]
    with Pool(16) as pool:
        lines = pool.map(job, pairs, chunksize=4000)
    with open("cellvec45.txt", "w") as f:
        f.write(f"{len(lines)}\n" + "\n".join(lines) + "\n")
    print(len(lines))
