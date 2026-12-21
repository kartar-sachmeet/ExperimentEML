"""Fetch just the EMA encoder from the official V-JEPA 2.1 ViT-L ZIP."""
from pathlib import Path
import hashlib
import subprocess
import zipfile
import torch
from concurrent.futures import ThreadPoolExecutor
import os
import collections

EXPECTED = 'cca8d4731ee5f75ecb6bb845f5693c54ad01d8865f8987158c2af2b310fe2114'
URL = 'https://dl.fbaipublicfiles.com/vjepa2/vjepa2_1_vitl_dist_vitG_384.pt'
CACHE = Path(__file__).parent/'results'/'vjepa_ema.pt'


def fetch(start,end):
    block = subprocess.check_output(['curl','-fsSL','--retry','3','-r',f'{start}-{end-1}',URL])
    if len(block) != end-start:
        raise IOError(len(block))
    return block


def main():
    size = 5151198524
    with CACHE.open('r+b' if CACHE.exists() else 'w+b') as f:
        f.truncate(size)
        def install(start,end):
            data = fetch(start,end)
            f.seek(start)
            f.write(data)
            f.flush()
        install(0,2**20)
        install(size-2**20,size)
        with zipfile.ZipFile(f) as z:
            entries = z.infolist()
            for entry in entries:
                if '/data/' not in entry.filename and 2**20 < entry.header_offset < size-2**20:
                    install(entry.header_offset,entry.header_offset+entry.file_size+256)
            import pickle
            import io
            class Metadata(pickle.Unpickler):
                def persistent_load(self,pid):
                    return pid[2]
                def find_class(self,module,name):
                    if name=='_rebuild_tensor_v2':
                        return lambda storage,*args:storage
                    if module=='torch' and name.endswith('Storage'):
                        return str
                    if module=='collections' and name=='OrderedDict':
                        return collections.OrderedDict
                    raise ValueError(module,name)
            state = Metadata(io.BytesIO(z.read(entries[0]))).load()
            keys = set(state['ema_encoder'].values())
            selected = [e for e in entries if e.filename.split('/')[-1] in keys]
            start = min(e.header_offset for e in selected)
            end = max(e.header_offset+e.file_size+256 for e in selected)
            print(len(keys),start,end,flush=True)
            chunk = 16*2**20
            def download(pos):
                length = min(chunk,end-pos)
                if os.pread(f.fileno(),4096,pos+length-4096).strip(bytes(1)):
                    return
                data = fetch(pos,pos+length)
                if os.pwrite(f.fileno(),data,pos)!=length:
                    raise IOError(pos)
                print(pos,flush=True)
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(download,range(start,end,chunk)))
            for entry in selected:
                z.read(entry)
    print(list(load())[:20])


def load():
    state = torch.load(CACHE,map_location='cpu',mmap=True,weights_only=True)
    weights = {k.removeprefix('module.backbone.'):v for k,v in state['ema_encoder'].items()}
    if sum(v.numel() for v in weights.values())!=304680960:
        raise ValueError('Unexpected EMA architecture')
    digest = hashlib.sha256()
    for v in weights.values():
        digest.update(v.numpy().data)
    if digest.hexdigest()!=EXPECTED:
        raise ValueError('Incomplete or changed EMA weights. Run fetch_backbone first.')
    return weights


if __name__=='__main__':
    main()
