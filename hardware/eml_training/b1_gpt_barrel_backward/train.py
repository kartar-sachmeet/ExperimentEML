"""Train two independent blocks on CXXRTL pins, with integer and autograd scoreboards."""
import json
import os
import subprocess
import sys
import torch
from oracle import D, backward, bits, f32, forward, optimizer, reduce24, value

N=24
STEPS=32
LR=7
WD=16
# Each intermediate is live. Distinct SSA destinations keep the full forward trace observable.
def compile_block():
    from eml.circuit import Circuit
    circuit = Circuit()
    weight, feature = circuit.leaf(1), circuit.leaf(2)
    h = feature
    for _ in range(62):
        h = circuit.eml(weight,h)
    h = circuit.eml(feature,h)
    circuit.outputs['prediction'] = circuit.eml(h,h)
    return [(i,l,r) for i,(l,r) in enumerate(zip(circuit.left,circuit.right)) if l>=0]

GATES=compile_block()

def exact(w,x):
    slots={0:w,1:x}
    # Independent source-level recurrence, without decoding the instruction stream.
    h=x
    for i in range(62):
        h=torch.exp(w)-torch.log(h)
        slots[2+i]=h
    slots[64]=torch.exp(x)-torch.log(h)
    slots[65]=torch.exp(slots[64])-torch.log(slots[64])
    return slots

class Host:
    def __init__(self):
        self.p=subprocess.Popen([os.environ.get('B1_BENCH', D/'bench')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        self.comparisons=0

    def tx(self,commands):
        data=[]
        for i in range(0,len(commands),96):
            self.p.stdin.write('\n'.join(commands[i:i+96])+ '\nend\n')
            self.p.stdin.flush()
            while True:
                line=self.p.stdout.readline()
                if line=='end\n': break
                if not line: raise RuntimeError("RTL simulator exited")
                data.append(int(line))
        return data

    def compare(self, actual, expected, label):
        for i,(a,e) in enumerate(zip(actual,expected,strict=True)):
            if a!=bits(e):
                raise AssertionError(f'{label}[{i}]: hardware {a:08x} ({value(a)}) model {bits(e):08x} ({e})')
        self.comparisons+=len(actual)

def run(steps=STEPS):
    host=Host()
    torch.set_num_threads(1)
    torch.set_default_dtype(torch.float64)
    inputs=[[f32(.68+.009*i+.002*j) for i in range(N)] for j in range(2)]
    state=[(f32(.70+.02*j),0.,0.) for j in range(2)]
    xs=[torch.tensor(x) for x in inputs]
    targets=[exact(torch.tensor(.98+.02*j),x)[65].detach() for j,x in enumerate(xs)]
    weights=[torch.tensor(w,requires_grad=True) for w,_,_ in state]
    opt=torch.optim.AdamW(weights,lr=2**-LR,betas=(7/8,31/32),eps=2**-24,weight_decay=2**(LR-WD))
    writes=[f'write 0 2 {i} 0 {(d<<14)|(l<<7)|r}' for i,(d,l,r) in enumerate(GATES)]
    for j,(w,m,v) in enumerate(state):
        writes += [f'write {j} {kind} 0 0 {bits(y)}' for kind,y in enumerate([w,m,v],3)]
        for i,x in enumerate(inputs[j]):
            for k,s,y in [(0,0,w),(0,1,x),(1,0,0),(1,1,0)]:
                writes.append(f'write {j} {k} {s} {i} {bits(y)}')
    host.tx(writes)
    trace=[];cycles={};max_fwd=max_grad=0
    for t in range(1,steps+2):
        cycles['forward']=host.tx([f'run 0 64 0 {t} {LR} {WD}'])[0]
        seeds=[]; grads=[]; loss=[]; pt_loss=[]
        for j,(w,m,v) in enumerate(state):
            model=[];tapes=[]
            for x in inputs[j]:
                slots=[w,x]; tape=[]
                for _,left,right in GATES:
                    y,rec=forward(slots[left],slots[right]);slots.append(y);tape.append(rec)
                model.append(slots);tapes.append(tape)
            actual=host.tx([f'read {j} 0 {dst} {i}' for dst,_,_ in GATES for i in range(N)])
            host.compare(actual,[s[d] for d,_,_ in GATES for s in model],f'fwd {j}/{t}')
            leaf=torch.full((N,),w,requires_grad=True)
            full=exact(leaf,xs[j])
            ref=torch.stack([full[d] for d,_,_ in GATES])
            observed=torch.tensor([value(a) for a in actual]).reshape(64,N)
            max_fwd=max(max_fwd,((observed-ref).abs()/ref.abs()).max().item())
            loss.append(((observed[-1]-targets[j])**2).mean().item())
            seed=[f32(y) for y in (2*(observed[-1]-targets[j])/N).tolist()]
            # Differentiate the exact loss, including its own output-derived upstream seed.
            g_exact=torch.autograd.grad(((full[65]-targets[j])**2).mean(),leaf)[0]
            pt_loss.append(((exact(weights[j],xs[j])[65]-targets[j])**2).mean())
            bars=[]
            for i,upstream in enumerate(seed):
                bar=[0.]*66;bar[-1]=upstream
                for (dst,l,r),tape in zip(reversed(GATES),reversed(tapes[i])):
                    g=bar[dst];bar[dst]=0.
                    bar[l]=f32(bar[l]+backward(g,tape))
                    bar[r]=f32(bar[r]+backward(g,tape,True))
                bars.append(bar[0])
                seeds.extend([f'write {j} 1 65 {i} {bits(upstream)}', f'write {j} 1 1 {i} 0'])
            grads.append((bars,g_exact))
        trace.append({'step':t-1,'rtl_loss':loss,'torch_loss':[z.item() for z in pt_loss]})
        if t>steps: break
        host.tx(seeds)
        cycles['reverse']=host.tx([f'run 1 64 0 {t} {LR} {WD}'])[0]
        for j,(bars,ref) in enumerate(grads):
            raw=host.tx([f'read {j} 1 0 {i}' for i in range(N)])
            host.compare(raw,bars,f'bar {j}/{t}')
            g=torch.tensor([value(a) for a in raw])
            max_grad=max(max_grad,((g-ref).abs()/ref.abs()).max().item())
        cycles['optimizer']=host.tx([f'run 2 64 0 {t} {LR} {WD}'])[0]
        for j,(bars,_) in enumerate(grads):
            g=reduce24(bars)
            host.compare(host.tx([f'grad {j}']),[g],'reduction')
            state[j]=optimizer(*state[j],g,t,LR,WD)
            host.compare(host.tx([f'read {j} {k} 0 0' for k in (3,4,5)]),state[j],'w/m/v')
        opt.zero_grad();sum(pt_loss).backward();opt.step()
    host.p.stdin.close()
    assert host.p.wait()==0
    report=dict(steps=steps,contexts=N,lanes=2,gates=len(GATES),bit_exact_words=host.comparisons,
                max_forward_relative=max_fwd,max_parameter_gradient_relative=max_grad,cycles=cycles,
                loss_drop=[a/b for a,b in zip(trace[0]['rtl_loss'],trace[-1]['rtl_loss'])],
                final_loss_relative=[abs(a-b)/b for a,b in zip(trace[-1]['rtl_loss'],trace[-1]['torch_loss'])],
                trace=trace)
    return report

if __name__=='__main__':
    report=run(int(sys.argv[1]) if len(sys.argv)>1 else STEPS)
    print(json.dumps({k:v for k,v in report.items() if k!='trace'}),flush=True)
    if report['steps']==STEPS: (D/'training.json').write_text(json.dumps(report,indent=2)+'\n')
