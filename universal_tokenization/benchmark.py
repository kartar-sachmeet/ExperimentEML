"""Train-only fits. Query and gallery orders independently shuffled at evaluation."""
from dataclasses import asdict
from time import perf_counter
import json
import numpy as np
from world import dataset, names, tokenize
from core import (AlignmentOperator, ReconstructionOperator, InformationSignature,
                  SharedLatentSpace, ExperimentResult, unit, HardwareTokenFormat)

def groups(values):
    result={}
    for i,v in enumerate(values):
        key=v if isinstance(v,str) else np.asarray(v).tobytes()
        result.setdefault(key,[]).append(i)
    return list(result.values())

def signature(values,r):
    g=groups(values)
    return asdict(InformationSignature(len(g),len(g)/len(r),
        [name for j,name in enumerate(names) if all(np.ptp(r[ix,j])==0 for ix in g)]))

def recall(x,y,seed):
    # Average over uniform tie breaking, including exact duplicates.
    rng=np.random.default_rng(seed)
    i,j=rng.permutation(len(x)),rng.permutation(len(y))
    scores=unit(x[i])@unit(y[j]).T
    target=scores[np.arange(len(x)),np.argsort(j)[i],None]
    ahead=(scores>target).sum(1)
    ties=(scores==target).sum(1)
    return [float(np.clip((k-ahead)/ties,0,1).mean()) for k in (1,5,10)]

def rank(z):
    s=np.linalg.svd(z-z.mean(0),compute_uv=False)**2
    if s.sum()<1e-20:
        return 0.
    p=s/s.sum()
    return float(np.exp(-p@np.log(p+1e-30)))

def pca(x,k=16):
    return np.linalg.svd(x-x.mean(0),full_matrices=False)[2][:k].T

def run(seed,save=False):
    t=perf_counter()
    rows,n,raw,tok,x=dataset(seed)
    rng=np.random.default_rng(seed)
    test=rows[n:]
    audit={}
    for m,v in x.items():
        audit[m]={}
        for name,data in [('raw',raw[m]),('pool',v),('length',[len(a) for a in raw[m]]),
                          ('count',[len(a.tokens) for a in tok[m]])]:
            audit[m][name]=[signature(data,rows),signature(data[n:],test)]
        size=[len(a) if isinstance(a,str) else a.nbytes for a in raw[m]]
        audit[m]['raw_bytes']=float(np.mean(size))
        audit[m]['tokens']=len(tok[m][0].tokens)
        audit[m]['raw_over_pool32']=float(np.mean(size)/768)
    audit['prep_seconds']=perf_counter()-t
    latent=SharedLatentSpace()
    start=perf_counter()
    b={m:latent.encode(v) for m,v in x.items()}
    audit['encode_seconds']=perf_counter()-start
    # Independent diagnostic only. No tags reach the blind retrieval arms.
    modality=AlignmentOperator(np.vstack([z[:n] for z in b.values()]),
                               np.eye(len(b)).repeat(n,axis=0))
    audit['modality_accuracy']={m:float((modality(z[n:]).argmax(1)==i).mean())
                                for i,(m,z) in enumerate(b.items())}
    out={}
    display={}
    def score(key,a,y,params,start,pairs=0,source='image',target='text'):
        elapsed=perf_counter()-start
        t=perf_counter()
        a,y=unit(a),unit(y)
        q,g=a[n:],y[n:]
        factors=rows*2.-1
        # Readout trained only on target codes, then transferred to source.
        pred=AlignmentOperator(y[:n],factors[:n])(q)>0
        rec=ReconstructionOperator(a[:n],unit(x[source][:n]))(q)
        err=np.mean(np.sum((rec-unit(x[source][n:]))**2,1))
        shared=[names.index(f) for f in names if f in audit[source]['raw'][0]['recoverable']
                and f in audit[target]['raw'][0]['recoverable']]
        d=dict(forward=recall(q,g,seed),reverse=recall(g,q,seed),
               cosine_loss=float(1-(q*g).sum(1).mean()),reconstruction_nmse=float(err),
               transfer_qa=float((pred[:,shared]==test[:,shared]).mean()),
               qa_per_factor=(pred==test).mean(0).tolist(),
               rank=[rank(q),rank(g)],spread=float(np.var(q,0).sum()),
               trainable=int(params),pairs=int(pairs),fit_transform_s=elapsed,
               eval_probe_s=perf_counter()-t,width=q.shape[1],
               source=source,target=target)
        # Semantically correct if all observable shared factors agree.
        sim=q@g.T
        best=(sim==sim.max(1,keepdims=True))
        good=(test[:,None,shared]==test[None,:,shared]).all(-1)
        d['shared_r1']=float(((best&good).sum(1)/best.sum(1)).mean())
        out[key]=d
        if save and key in ('B','D','E','H_shuffle','A','F_sphere','local_64','local_192'):
            z=np.vstack([q,g])
            display[key]=dict(coords=((z-z.mean(0))@pca(z,2)).round(6).tolist(),
                              nn=np.argsort(-(q@g.T),axis=1)[:,:5].tolist(),
                              recall=d['forward'][0])
    for m in ['symbol','text','audio','video']:
        score('B' if m=='text' else 'B_'+m,b['image'],b[m],0,perf_counter(),target=m)
    for mode in ['log','sphere','polar']:
        t=perf_counter()
        score('F_'+mode,latent.encode(x['image'],mode),latent.encode(x['text'],mode),0,t)
    u,v=b['image'],b['text']
    t=perf_counter()
    factors=rows*2.-1
    f,h=[AlignmentOperator(a[:n],factors[:n]) for a in [u,v]]
    score('A',f(u),h(v),f.parameters+h.parameters,t)
    for key,tag in [('C',1.),('G',0.)]:
        t=perf_counter()
        joint=np.column_stack((np.vstack([u,v]),np.repeat([tag,-tag],len(u))))
        train=np.vstack([joint[:n],joint[len(u):len(u)+n]])
        P=pca(train)
        a,y=np.split((joint-train.mean(0))@P,2)
        score(key,a,y,P.size,t)
    # Common anchor-freezing policy: fit target coordinates on unpaired train text.
    t=perf_counter()
    P=pca(v[:n])
    teacher=(v-v[:n].mean(0))@P
    audit['teacher_fit_s']=perf_counter()-t
    def adapt(key,z,labels=teacher,k=n,src='image',dst='text',gallery=None):
        t=perf_counter()
        fit=AlignmentOperator(z[:k],labels[:k])
        score(key,fit(z),teacher if gallery is None else gallery,fit.parameters,t,k,src,dst)
        return fit
    sym=b['symbol']
    target=(sym-sym[:n].mean(0))@pca(sym[:n])
    adapt('D_symbol',u,target,dst='symbol',gallery=target)
    for k in [4,8,16,32,64,128]:
        adapt('D_'+str(k),u,k=k)
    fit=adapt('D',u)
    for m in ['video','audio']:
        adapt('D_'+m,b[m],src=m)
    for mode in ['sphere','polar','log']:
        adapt('D_'+mode,latent.encode(x['image'],mode))
    from world import local_features
    local=latent.encode(local_features(raw['image']))
    for k in [8,32,64,n]:
        adapt('local_'+str(k),local,k=k)
    # Separate RNG keeps later controls unchanged. Test-only camera and palette shifts.
    other=np.random.default_rng(seed+2000)
    images=np.stack(raw['image'])
    shifted=np.roll(images,1,axis=2)
    gray=np.repeat(images.mean(3,keepdims=True),3,axis=3)
    for label,obs in [('shift',shifted),('gray',gray)]:
        for method,orig,novel in [('local',local,latent.encode(local_features(obs))),
                                  ('patch',u,latent.encode(np.stack([tokenize(a).pool() for a in obs])))]:
            adapt(method+'_'+label,np.vstack([orig[:n],novel[n:]]))
    adapt('local_shuffle',local,teacher[other.permutation(n)])
    score('local_frozen',local,v,0,perf_counter())
    audit['local_raw_distinct']=len(groups(local))
    audit['local_shuffle_mean']=np.mean([
        recall(AlignmentOperator(local[:n],teacher[other.permutation(n)])(local[n:]),
               teacher[n:],seed) for _ in range(32)],0).tolist()
    q=lambda z: np.rint(z*2**32)/2**32
    adapter=AlignmentOperator(local[:n],teacher[:n])
    fixed=q(q(local[n:]-adapter.mean)@q(adapter.w)+q(adapter.bias))
    audit['rounded_io_r1']=recall(fixed,q(teacher[n:]),seed)[0]
    # Width-matched nonlinear lift for polar.
    adapt('D_quadratic',np.column_stack((u,u[:,::2]**2+u[:,1::2]**2)))
    # JEPA-style single shared predictor, fixed text target, masked contexts.
    for key,inputs in [('E',[u,v]),('E_multi',[u,v,sym,b['video'],b['audio']])]:
        t=perf_counter()
        train=np.vstack([a[:n] for a in inputs])
        masked=train*(rng.random(train.shape)>.15)/.85
        pred=AlignmentOperator(masked,np.tile(teacher[:n],(len(inputs),1)))
        score(key,pred(u),teacher,pred.parameters,t,n)
        if key=='E_multi':
            for m in ['video','audio','symbol']:
                score(key+'_'+m,pred(b[m]),teacher,pred.parameters,perf_counter(),n,m)
    t=perf_counter()
    rot=np.linalg.qr(rng.normal(size=(16,16)))[0]
    score('H_rotation',fit(u),teacher@rot,fit.parameters,t,n)
    score('H_projection',fit(u),teacher@rng.normal(size=(16,16)),fit.parameters,perf_counter(),n)
    scrambled=np.stack([tokenize(a,rng).pool() for a in raw['image']])
    adapt('H_coords',latent.encode(scrambled))
    ix={tuple(r):i for i,r in enumerate(rows)}
    flip=rows.copy()
    flip[:,4]=1-flip[:,4]
    adapt('H_wrong',u,teacher[[ix[tuple(r)] for r in flip]])
    flip=rows.copy()
    flip[:,7]=1-flip[:,7]
    adapt('H_height',u,teacher[[ix[tuple(r)] for r in flip]])
    # Orderless view matched in width. Patch channel totals only.
    bag=x['image'].reshape(len(u),64,3).sum(1)
    bag=latent.encode(np.pad(bag,((0,0),(0,189))))
    for k in [8,32,64,n]:
        adapt('bag_'+str(k),bag,k=k)
    shuffled=[]
    for rep in range(32):
        labels=teacher[rng.permutation(n)]
        if not rep:
            adapt('H_shuffle',u,labels)
        z=AlignmentOperator(u[:n],labels)(u[n:])
        shuffled.append(recall(z,teacher[n:],seed))
    audit['shuffle_mean']=np.mean(shuffled,0).tolist()
    audit['shuffle_sd']=np.std(shuffled,0).tolist()
    audit['random_gallery_mean']=np.mean([recall(fit(u[n:]),rng.permutation(teacher[n:]),seed)
                                         for _ in range(128)],0).tolist()
    # Match lengths without other inputs. Constant image length forces ties.
    adapt('H_length',np.array([[len(a)] for a in raw['image']],float))
    # One-factor interventions on the full grid (descriptive, includes training rows).
    qa=AlignmentOperator(unit(teacher[:n]),factors[:n])
    predicted=qa(unit(fit(u)))>0
    audit['shape_probe_flip']={}
    for col in [0,2]:
        altered=rows.copy()
        altered[:,col]=1-altered[:,col]
        ids=[ix[tuple(r)] for r in altered]
        audit['shape_probe_flip'][names[col]]=float((predicted[:,0]!=predicted[ids,0]).mean())
    # Analytical symmetry control in an independent orthogonal world.
    z=rng.normal(size=(80,16))
    audit['anchor']={}
    for k in [1,4,8,15,16]:
        estimate=np.linalg.pinv(z[:k])@(z[:k]@rot)
        audit['anchor'][k]=dict(error=float(np.linalg.norm(estimate-rot)),
                               r1=recall(z[16:]@estimate,z[16:]@rot,seed)[0])
    audit['motion_flip_distance']={}
    flip=rows.copy()
    flip[:,6]=1-flip[:,6]
    j=[ix[tuple(r)] for r in flip]
    for m,a in b.items():
        audit['motion_flip_distance'][m]=float(np.linalg.norm(a-a[j],axis=1).mean())
    # Predict image reflection in spatial coordinates (excluding camera offset).
    rawflip=np.stack([tokenize(a[:,::-1]).pool() for a in raw['image']])
    audit['reflection_max']=float(abs(latent.encode(rawflip).reshape(-1,8,8,3)[:,:,::-1]
                                     -u.reshape(-1,8,8,3)).max())
    hw=HardwareTokenFormat()
    audit['packing']={}
    for m,a in b.items():
        t=perf_counter()
        padded=np.pad(a,((0,0),(0,1536-a.shape[1])))
        payload=hw.pack(padded)
        elapsed=perf_counter()-t
        err=np.max(abs(np.frombuffer(payload,'<i8').reshape(padded.shape)/2**32-padded))
        audit['packing'][m]=dict(us_row=elapsed*1e6/len(a),max_error=float(err),
                                 output_MB_s=len(payload)/elapsed/1e6)
    # Cancellation and signed-log product test on the fitted adapter.
    z=u[n:]-fit.mean
    w=fit.w
    with np.errstate(divide='ignore'):
        logz=np.log(abs(z))
        logw=np.log(abs(w))
        products=np.sign(z[:,:,None])*np.sign(w)*np.exp(logz[:,:,None]+logw)
    audit['signed_log_gap']=float(np.max(abs(products.sum(1)-z@w)))
    audit['inference_us']={}
    for m,a in x.items():
        t=perf_counter()
        for _ in range(4):
            fit(latent.encode(a))
        audit['inference_us'][m]=(perf_counter()-t)*1e6/(4*len(a))
    if save:
        from pathlib import Path
        Path('.work').mkdir(exist_ok=True)
        words=np.frombuffer(hw.pack(np.pad(u[n],(0,1344))),'<u8')
        digest=0
        with open('.work/row.hex','w') as f:
            for w in words:
                print(f'{w:016x}',file=f)
                digest=(((digest<<1)|(digest>>63))^int(w))%(1<<64)
        Path('.work/expected').write_text(f'{digest:016x}')
        samples=[]
        for i in range(n,len(rows)):
            samples.append(dict(text=raw['text'][i],symbol=raw['symbol'][i],
                bits=rows[i].tolist(),frames=raw['video'][i].reshape(3,-1).tolist(),
                audio=raw['audio'][i].round(5).tolist(),
                pool={m:a[i].round(5).tolist() for m,a in x.items()},
                tokens={m:len(ts[i].tokens) for m,ts in tok.items()}))
        with open('data.js','w') as file:
            file.write('const DATA='+json.dumps(dict(samples=samples,arms=display,names=names),
                                               separators=(',',':'))+';')
    return asdict(ExperimentResult(seed,out,audit))

if __name__=='__main__':
    records=[run(seed,seed==17) for seed in (17,31,53,71,97,109,127,149)]
    with open('results.json','w') as f:
        json.dump(records,f,indent=2,allow_nan=False)
