"""Chronological selection with one-bar execution delay and two-bar label horizon."""
import csv
from pathlib import Path
import sys

import numpy as np
from scipy.stats import kurtosis, norm, skew

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "eml-core-rs"))
from eml_core_rs import batch

FEATURES = ("obi", "trade_flow", "vol_ratio", "spread_z", "ret_short", "ret_med", "queue_imb")


def market(n=10000, seed=20261206, null=False, interaction=False):
    """A planted persistent imbalance premium, or independent martingale increments."""
    rng = np.random.default_rng(seed)
    noise, innovations = rng.standard_normal((2, n))
    regime = False
    obi = flow = intensity = 0.
    x = np.zeros((7, n))
    ret, costs = np.zeros(n), np.zeros(n)
    for t in range(n):
        if rng.random() < (0.018 if regime else 0.007):
            regime = not regime
        vol = 0.0014 if regime else 0.00065
        count = rng.poisson(0.45 + intensity)
        intensity = 0.72*intensity + 0.16*count
        buy = rng.binomial(count, 0.5+0.35*np.tanh(obi))
        flow = 0.6*flow + 0.4*(2*buy-count)
        obi = 0.93*obi + 0.18*innovations[t] + 0.05*flow
        queue = np.tanh(obi + 0.28*rng.normal())
        spread = (1.1+0.8*regime+0.2*abs(queue))*1e-4
        costs[t] = spread/2 + 0.000025 + (0.16+0.05*count)*1e-4
        premium = 0.0008*np.tanh(obi)
        if interaction:
            # Explicit positive control: return/imbalance interaction at decision time.
            premium = 0.003*np.sign(x[0,t-2]*x[4,t-2]) if t>=2 else 0.
        ret[t] = noise[t]*vol + (0 if null else premium)
        x[:, t] = [np.tanh(obi), np.tanh(flow), vol/0.001-1, (spread-0.00015)/0.0001,
                   np.tanh(ret[t]/0.001), np.tanh(ret[max(0,t-7):t+1].sum()/0.003), queue]
    # Decision after t, fill at t+1, realize close-to-close return ending at t+2.
    return x[:, :-2], ret[2:], costs[1:-1], costs[2:]


def load_ohlcv_csv(path, fee=0.000025, slippage=0.00002):
    """Chronological OHLCV, timestamp/date lexically sortable. Book fields are proxies."""
    with open(path, newline="") as f:
        rows = [{k.lower(): v for k, v in row.items()} for row in csv.DictReader(f)]
    if len(rows)<5 or min(fee,slippage)<0:
        raise ValueError("Need at least five bars and nonnegative costs")
    dates = [r.get("timestamp", r.get("date", "")) for r in rows]
    if any(not d for d in dates) or any(b<=a for a,b in zip(dates,dates[1:])):
        raise ValueError("Expected strictly increasing ISO timestamp/date")
    o,h,l,c,v = np.array([[float(r[k]) for k in ("open","high","low","close","volume")] for r in rows]).T
    if not np.isfinite([o,h,l,c,v]).all() or (l<=0).any() or (v<0).any() or (h<np.maximum(o,c)).any() or (l>np.minimum(o,c)).any():
        raise ValueError("Invalid OHLCV")
    ret = np.r_[0., c[1:]/c[:-1]-1.]
    width = np.maximum(h-l,c*1e-8)
    obi=(2*c-l-h)/width
    def trailing(a):
        sums=np.r_[0.,np.cumsum(a)]
        end=np.arange(1,len(a)+1)
        return (sums[end]-sums[np.maximum(end-16,0)])/np.minimum(end,16)
    spread=np.maximum(1e-5,0.05*width/c)
    x=np.array([obi,np.sign(c-o)*v/(1+trailing(v)),np.abs(ret)/(1e-6+trailing(abs(ret)))-1,
                spread/trailing(spread)-1,np.tanh(100*ret),np.tanh(400*trailing(ret)),(c-o)/width])
    costs=spread/2+fee+slippage
    return x[:,:-2],ret[2:],costs[1:-1],costs[2:]


def library(count=2048, seed=1357):
    rng=np.random.default_rng(seed)
    programs=dict.fromkeys((i,) for i in range(7))
    while len(programs)<count:
        tokens=[int(rng.integers(7))]
        for _ in range(int(rng.integers(1,6))):
            if rng.random()<0.16:
                tokens.append(10)
            else:
                tokens.extend([int(rng.integers(7)),int(rng.integers(7,10))])
        programs[tuple(tokens)]=None
    return np.array([list(p)+[255]*(15-len(p)) for p in programs],np.uint8)


def position(code,x):
    stack=[]
    for t in code:
        if t==255: break
        if t<7: stack.append(x[t])
        elif t==10: stack[-1]=-stack[-1]
        else:
            b=stack.pop()
            op={7:np.add,8:np.subtract,9:np.multiply}[t]
            stack[-1]=op(stack[-1],b)
    return np.clip(stack[0],-1,1)


def dsr(pnl,trial_scores,n_trials):
    """Per-bar Sharpe, Euler extreme-value benchmark and Pearson kurtosis."""
    sr=pnl.mean()/pnl.std(ddof=1) if pnl.std(ddof=1)>0 else 0.
    gamma=np.euler_gamma
    hurdle=trial_scores.std(ddof=1)*((1-gamma)*norm.ppf(1-1/n_trials)
                                      +gamma*norm.ppf(1-1/(n_trials*np.e)))
    if pnl.std()==0: return 0.,float(hurdle)
    variance=1-skew(pnl)*sr+(kurtosis(pnl,fisher=False)-1)*sr**2/4
    return float(norm.cdf((sr-hurdle)*np.sqrt(len(pnl)-1)/np.sqrt(variance))),float(hurdle)


def folds(n,embargo=16):
    edges=np.linspace(n//3,n,5,dtype=int)
    for lo,hi in zip(edges,edges[1:]):
        yield slice(0,lo-2-embargo),slice(lo,hi)


def discover(data, codes=None, grade="EMPIRICAL_OOS_BENCHMARK"):
    x,y,c,exit_cost=data
    codes=library() if codes is None else codes
    if len(y)<300 or len(codes)<2: raise ValueError("Insufficient bars or trials")
    parts=[]; stressed=[]; selected=[]; trial_sets=[]
    for train,test in folds(len(y)):
        scores=batch(codes,x[:,train],y[train],c[train],exit_cost=exit_cost[train][-1])[:,0]
        winner=int(np.argmax(scores))
        pos=position(codes[winner],x[:,test])
        paid=np.abs(np.diff(pos,prepend=0.))*c[test]
        paid[-1]+=abs(pos[-1])*exit_cost[test][-1]
        gross=pos*y[test]
        parts.append(gross-paid);stressed.append(gross-2*paid)
        selected.append(winner);trial_sets.append(scores)
    pnl=np.concatenate(parts)
    # Conservative dispersion: largest train-fold cross-trial SD; count every fold search.
    trials=len(codes)*len(selected)
    widest=max(trial_sets,key=lambda s:s.std(ddof=1))
    prob,hurdle=dsr(pnl,widest,trials)
    net=float(pnl.sum());stress=float(np.concatenate(stressed).sum())
    return dict(grade=grade,formulas=len(codes),N_trials=trials,
                selected=selected,oos_bars=len(pnl),per_bar_sharpe=float(pnl.mean()/pnl.std(ddof=1)),
                net_return_sum=net,double_cost_return_sum=stress,dsr=prob,sharpe_hurdle=hurdle,
                accepted=bool(prob>=0.95 and net>0 and stress>0))
