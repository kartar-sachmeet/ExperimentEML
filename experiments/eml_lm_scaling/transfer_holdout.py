"""Fresh, graph-disjoint challenge. No gold length or intermediate nodes at decoding."""
import json
import torch
from .chain_data import pairs,verify_pair
from .transfer_chain import TripleLM,ROOT,advance


def graph(text):
    return tuple(sorted(text.split(b";")[:-1]))


def novel():
    seen = set()
    for seed in (42,43,44):
        for step in range(1200):
            hops = 1 if step<200 or step%5==0 else 2
            for p,_,q,_ in pairs(seed*10000+step,8,hops,"train"):
                seen.update((graph(p),graph(q)))
    result = {}
    for hops in (1,2,3):
        rows = []
        for pair in pairs(51729,500,hops,"train"):
            verify_pair(pair,hops,"train")
            p,a,q,b = pair
            if graph(p) in seen or graph(q) in seen:
                continue
            rows.extend([(p,a),(q,b)])
            seen.update((graph(p),graph(q)))
            if len(rows)==200:
                break
        if len(rows)!=200:
            raise ValueError("not enough new graphs")
        result[hops]=rows
    return result


def render(p,style):
    if style=="usual":
        return p
    if style=="colon":
        return p.replace(b">",b":")
    edges = p.split(b";")[:-1]
    return b" | ".join(x[-1:]+b"<-"+x[:1] for x in edges)+b" | from "+p[-2:]


@torch.no_grad()
def predict(model,rows,style):
    x = torch.tensor([list(render(p,style)) for p,a in rows])
    outputs = [bytearray() for _ in rows]
    for _ in range(5):
        token = torch.cat([model.recall(z).argmax(1) for z in x.split(32)])
        for s,t in zip(outputs,token.tolist()):
            if not s or not s[-1:].isdigit():
                s.append(t)
        x = advance(x,token)
    correct = [s==a for s,(_,a) in zip(outputs,rows)]
    return sum(a and b for a,b in zip(correct[::2],correct[1::2]))


if __name__=="__main__":
    torch.set_num_threads(1)
    data = novel()
    for seed in (42,43,44):
        model = TripleLM().eval()
        model.load_state_dict(torch.load(ROOT/f"chain_{seed}_1.pt",weights_only=True))
        print(json.dumps(dict(seed=seed,exact_path_pairs={
            style:[predict(model,rows,style) for rows in data.values()]
            for style in ("usual","colon","reversed")})))
