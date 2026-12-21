"""Build independent float64 comparisons and per-epoch HBM scoreboards."""
import json

import torch

import ref_trainer as ref


def generate(root=ref.HERE):
    prog, initial, x, _ = ref.init_state()
    state = ref.train_bits()
    _, _, _, descriptors = ref.layout()
    mem = ref.initial_words(state)
    root.mkdir(parents=True, exist_ok=True)
    (root / 'hbm_init.txt').write_text(''.join(f'{a:x} {w:x}\n' for a, w in sorted(mem.items())))
    (root / 'descriptors.txt').write_text(''.join(' '.join(f'{v:x}' for v in d)+'\n' for d in descriptors))
    tensor = lambda data: torch.tensor(data, dtype=torch.float64)
    targets = tensor(list(map(ref.value, state['targets'])))
    def forward(w):
        h = tensor(x)
        outputs = []
        for t, program in enumerate(prog):
            for p in program:
                h = torch.exp(w[t, p]) - torch.log(h)
            outputs.append(h)
        return outputs

    baseline = torch.nn.Parameter(tensor(initial))
    adam = torch.optim.AdamW([baseline], lr=2**-ref.LR, betas=(7/8, 31/32),
                             eps=2**-24, weight_decay=2**(ref.LR-ref.WD))
    weights = tensor(initial)
    def rel(actual, expected):
        return ((actual-expected).abs()/expected.abs()).max().item()
    forward_error = grad_error = 0.
    losses, torch_losses, lines = [], [], []
    for step in state['hist']:
        weights.requires_grad_()
        checkpoint, y = forward(weights)
        ((y-targets).square().sum()/32).backward()
        observed = lambda words: tensor([ref.value(w) for w in words])
        forward_error = max(forward_error, rel(observed(step['y']), y.detach()),
                            rel(observed(step['c0']), checkpoint.detach()))
        for t in range(2):
            grad_error = max(grad_error, rel(observed(step['grad'][t]), weights.grad[t]))
        adam.zero_grad()
        torch_loss = (forward(baseline)[1]-targets).square().sum()/32
        torch_loss.backward()
        adam.step()
        losses.append(step['loss'])
        torch_losses.append(torch_loss.item())
        updates = ref.step_updates(mem, step)
        lines.append(str(len(updates))+'\n'+''.join(f'{a:x} {w:x}\n' for a,w in sorted(updates.items())))
        mem.update(updates)
        weights = torch.stack([observed(t) for t in step['w']])
    (root/'expected.txt').write_text(''.join(lines))
    result = dict(steps=ref.STEPS,contexts=ref.NC,gates_per_tile=ref.K,loss=losses,
                  torch_loss=torch_losses,loss_drop=losses[0]/losses[-1],
                  max_forward_relative_error=forward_error,max_gradient_relative_error=grad_error,
                  final_loss_relative_difference=abs(losses[-1]/torch_losses[-1]-1))
    (root/'reference.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=ref.HERE)
    generate(parser.parse_args().out)
