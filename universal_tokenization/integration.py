"""Optional local read-only checkpoints. No downloads. Run using repo venv."""
import sys, json, hashlib
from pathlib import Path
import torch
import torch.nn.functional as F
import numpy as np
from benchmark import recall,pca
from core import AlignmentOperator, unit, SharedLatentSpace, HardwareTokenFormat
from world import dataset,local_features
sys.path.extend(['..','/tmp/eml-qwen/lib'])
from experiments.jepa_2_0.models_jepa2 import Encoder
from experiments.jepa_2_0.fetch_backbone import CACHE
from experiments.eml_lm_scaling.qwen_integer import quant
from experiments.eml_lm_scaling.models import LogMuP_PureEML_LM, Shape, eml_center
from safetensors import safe_open
from tokenizers import Tokenizer

torch.set_num_threads(1)
torch.manual_seed(17)
folder=Path('/tmp/eml-r1')
def frozen_block(file,x):
    # Single position: softmax over one key = 1, so no Q,K or RoPE needed.
    def w(name):
        return file.get_tensor('model.layers.0.'+name).float()
    def norm(a,key):
        return F.rms_norm(a,(1536,),w(key+'_layernorm.weight'),1e-6)
    x=torch.tensor(x,dtype=torch.float32)
    z=norm(x,'input')
    v=F.linear(z,w('self_attn.v_proj.weight'),w('self_attn.v_proj.bias'))
    x=x+F.linear(v.reshape(len(x),2,128).repeat_interleave(6,1).flatten(1),
                 w('self_attn.o_proj.weight'))
    z=norm(x,'post_attention')
    return (x+F.linear(F.silu(F.linear(z,w('mlp.gate_proj.weight')))*
                       F.linear(z,w('mlp.up_proj.weight')),w('mlp.down_proj.weight'))).numpy()

@torch.inference_mode()
def main():
    rows,n,raw,_,x=dataset(17)
    images=torch.from_numpy(np.stack(raw['image'])).permute(0,3,1,2).float()/255
    enc=Encoder().eval()
    cp=CACHE.parent/'eml_360_jepa_c_student.pt'
    enc.load_state_dict(torch.load(cp,map_location='cpu',weights_only=True))
    def features(z):
        return F.avg_pool2d(z.transpose(1,2).reshape(-1,16,8,8),4).flatten(1).numpy()
    jepa=np.vstack([features(enc(im)) for im in images.split(8)])
    # Only mmap the existing image patch projection, no full ViT inference.
    state=torch.load(CACHE,map_location='cpu',mmap=True,weights_only=True)['ema_encoder']
    def patch(key):
        return state['module.backbone.patch_embed_img.proj.'+key]
    z=(images-torch.tensor([.485,.456,.406])[:,None,None])/torch.tensor([.229,.224,.225])[:,None,None]
    vit=F.conv2d(z,patch('weight').squeeze(2),patch('bias'),stride=16).flatten(1).numpy()
    # Fixed random compression avoids fitting a wide linear map.
    vit=vit@np.random.default_rng(17).normal(size=(vit.shape[1],192))
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    ids=[tok.encode(a,add_special_tokens=False).ids for a in raw['text']]
    results={'student_sha256':hashlib.sha256(cp.read_bytes()).hexdigest(),
             'token_length_range':[min(map(len,ids)),max(map(len,ids))]}
    with safe_open(folder/'model.safetensors',framework='pt',device='cpu') as file:
        table=file.get_slice('model.embed_tokens.weight')
        lookup={i:table[i:i+1].float()[0] for i in sorted(set(sum(ids,[])))}
        lang=torch.stack([torch.stack([lookup[i] for i in seq]).mean(0) for seq in ids])
        results['quant_parity']=HardwareTokenFormat().pack(lang.numpy())==quant(lang).numpy().tobytes()
        lang=lang.numpy().astype(float)
        mean=lang[:n].mean(0)
        P=pca(lang[:n])
        targets=(lang-mean)@P
        results['used_rows_sha256']=hashlib.sha256(lang.tobytes()).hexdigest()
        views={'local':SharedLatentSpace().encode(local_features(raw['image'])),'jepa':jepa,'vit_patch':vit,'pixels':SharedLatentSpace().encode(x['image'])}
        for name,z in views.items():
            a=unit(z-z[:n].mean(0))
            results[name]={}
            for k in (8,32,64,n):
                f=AlignmentOperator(a[:k],targets[:k])
                results[name][k]=dict(params=f.parameters,recall=recall(f(a[n:]),targets[n:],17))
            if name in ('jepa','local'):
                visual=f(a[n:])@P.T+mean
                null=np.pad(a[n:],((0,0),(0,1536-a.shape[1])))
                results[name+'_zero_pad']=recall(null,lang[n:],17)
                results[name+'_full_row']=recall(visual,lang[n:],17)
                block=frozen_block(file,np.vstack([visual,lang[n:],null]))
                left,right,zero=np.split(block,3)
                results[name+'_block0']=recall(left,right,17)
                results[name+'_block0_null']=recall(zero,right,17)
        # Native byte LM forward injection smoke test with random weights only.
        lm=LogMuP_PureEML_LM(Shape(16,32,1,2)).eval()
        tokens=torch.arange(8)[None]
        def inject(z):
            pos=torch.arange(z.shape[1])
            lag=pos[:,None]-pos
            bias=-torch.log1p(lag.clamp_min(0).float()).masked_fill(lag<0,torch.inf)
            return lm.output(eml_center(lm.blocks[0](z,bias)))
        results['lm_parity']=float((lm(tokens)-inject(lm.embedding(tokens))).abs().max())
        results['lm_finite']=bool(inject(enc(images[:1])[:,:8]).isfinite().all())
    Path('integration.json').write_text(json.dumps(results,indent=2))
    print(results)

if __name__=='__main__':
    main()
