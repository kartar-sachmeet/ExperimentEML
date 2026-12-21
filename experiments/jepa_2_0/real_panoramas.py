"""Reproducible Poly Haven photographic HDR panorama subset."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess
import re

ROOT = Path(__file__).parent
DATA = ROOT/'results'/'panoramas'
MANIFEST = ROOT/'results'/'polyhaven.json'


def get(url):
    return subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','60',
                                    '-A','ExperimentEML/1.0 panorama research',url])


def download(item):
    key = item['asset']
    if not re.fullmatch('[a-zA-Z0-9_-]+',key):
        raise ValueError(key)
    path = DATA/(key+'.rgb')
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==item.get('sha256'):
        return item
    url = f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/{key}_1k.hdr'
    raw = get(url)
    rgb = subprocess.run(['magick','hdr:-','-resize','512x256','-colorspace','sRGB',
                          '-depth','8','rgb:-'],input=raw,capture_output=True,check=True).stdout
    if len(rgb)!=512*256*3:
        raise ValueError(key)
    digest = hashlib.sha256(rgb).hexdigest()
    if item.get('sha256',digest)!=digest:
        raise ValueError('Image checksum changed for '+key)
    path.write_bytes(rgb)
    return dict(**item,sha256=digest) if 'sha256' not in item else item


def main():
    DATA.mkdir(exist_ok=True)
    if MANIFEST.exists():
        items = json.loads(MANIFEST.read_text())
    else:
        catalog = json.loads(get('https://api.polyhaven.com/assets?t=hdris'))
        items = []
        for category in ('indoor','outdoor'):
            candidates = [k for k,v in catalog.items() if v.get('attributes',{}).get('environment')==category]
            candidates.sort(key=lambda k:hashlib.sha256(k.encode()).digest())
            chosen = set()
            for key in candidates:
                group = key.split('_')[0]
                if group in chosen:
                    continue
                chosen.add(group)
                items.append(dict(asset=key,environment=category,split='train' if len(chosen)<=24 else 'test'))
                if len(chosen)==36:
                    break
            assert len(chosen)==36
    with ThreadPoolExecutor(4) as pool:
        rows = list(pool.map(download,items))
    MANIFEST.write_text(json.dumps(rows,indent=2)+'\n')
    print(len(rows),'photographs ready')


if __name__=='__main__':
    main()
