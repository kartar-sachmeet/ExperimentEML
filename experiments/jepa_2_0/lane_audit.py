"""Cycle-simulate every signed projection of a trained real-photo student."""
import json
from pathlib import Path
import subprocess
import sysconfig
import tempfile
import torch
from experiments.eml_lm_scaling.models import eml_squash
from .models_jepa2 import Encoder, Projection
from .photo_benchmark import view,photos,RESULTS

ROOT = RESULTS.parent
VENDOR = Path('experiments/aws_f2_results/vu47p_v2_and_b1_b2_collated_metrics.json')


def replay(exe,x,layer,vectors):
    z = eml_squash(x).reshape(-1,2,1,layer.din//2)
    wp,wm = layer.weights.clamp(-10,3.3).unbind()
    wp,wm,z = torch.broadcast_tensors(wp,wm,z)
    weights = torch.stack([wp,wp,wm,wm],-1)
    words = torch.stack([z.unsqueeze(-1).expand_as(weights),weights],-1)
    stream = (words*(1<<22)).round().int().numpy().tobytes()
    output = subprocess.run([exe],input=stream,capture_output=True,check=True)
    terms = torch.frombuffer(bytearray(output.stdout),dtype=torch.int32)
    assert terms.numel()==weights.numel()
    import numpy as np
    records = np.frombuffer(stream,dtype='<u4').reshape(-1,2)
    unsigned = terms.numpy().view('<u4')
    vectors.writelines(f'{a:08x}{b:08x}{c:08x}\n' for (a,b),c in zip(records,unsigned,strict=True))
    projected = terms.reshape(weights.shape).double().sum((-1,-2))/(1<<24)
    value = projected.transpose(-1,-2).reshape(*x.shape[:-1],layer.dout)+layer.bias
    return value.float(),int(output.stderr),terms.numel()


@torch.no_grad()
def main():
    torch.set_num_threads(16)
    model = Encoder()
    model.load_state_dict(torch.load(RESULTS/'photo_mixed.pt',weights_only=True))
    image = view(photos('test')[:1],torch.eye(3)[None],32)
    reference = model(image)
    stats = {}
    def hook(name,layer,args,result):
        simulated,cycles,terms = replay(exe,args[0],layer,vectors)
        stats[name] = dict(cycles=cycles,terms=terms,max_abs_error=(result-simulated).abs().max().item())
        return simulated
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp, (RESULTS/'photo_lane.hex').open('w') as vectors:
        exe = Path(tmp)/'lane'
        include = Path(sysconfig.get_paths()['purelib'])/'yowasp_yosys/share/include/backends/cxxrtl/runtime'
        import os
        subprocess.run(['g++','-std=c++17','-O2','-I.',f'-I{include}',ROOT/'replay_lane.cc','-o',exe],
                       env=dict(os.environ,TMPDIR=tmp),check=True)
        for name,layer in model.named_modules():
            if isinstance(layer,Projection):
                layer.register_forward_hook(lambda l,a,r,n=name:hook(n,l,a,r))
        simulated = model(image)
    vendor = json.loads(VENDOR.read_text())
    lane = vendor['builds']['fused_lse_lane']
    cycles = sum(s['cycles'] for s in stats.values())
    result = dict(layers=stats,cycles=cycles,part=vendor['part'],vendor=lane,
                  projected_ms=cycles/lane['routed_fmax_mhz']/1000,
                  dynamic_uj=cycles*lane['dynamic_pj_per_cycle_at_fmax']/1e6,
                  max_encoder_error=(simulated-reference).abs().max().item())
    print(result)
    if result['max_encoder_error']>.001:
        raise ArithmeticError('Projection replay exceeds tolerance')
    (RESULTS/'lane_replay.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
