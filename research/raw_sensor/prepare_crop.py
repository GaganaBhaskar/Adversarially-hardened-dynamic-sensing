"""Convert explicitly listed SIDD MAT captures to bounded mosaic crops after metadata review.
No download, demosaicing, black subtraction, scaling, or orientation inference.
"""
import argparse
import json
from pathlib import Path
import numpy as np
from pilot import digest, SPLIT

def crop(path,key,transpose,y,x):
    import h5py
    if h5py.is_hdf5(path):
        with h5py.File(path,'r') as f:
            d=f[key]
            if len(d.shape)!=2: raise ValueError('Need a 2D mosaic dataset')
            a=d[x:x+512,y:y+512].T if transpose else d[y:y+512,x:x+512]
    else:
        from scipy.io import loadmat
        if Path(path).stat().st_size>256*1024**2: raise ValueError('Non-HDF5 MAT exceeds local bound')
        a=loadmat(path,variable_names=[key])[key]
        if transpose: a=a.T
        a=a[y:y+512,x:x+512]
    if a.shape!=(512,512) or not np.isfinite(a).all() or a.min()<0 or a.max()>1:
        raise ValueError('Invalid normalized crop')
    return a.astype(np.float32)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manifest',required=True); p.add_argument('--out',required=True)
    a=p.parse_args(); m=json.loads(Path(a.manifest).read_text())
    meta=m['metadata']; role=m['role']
    if meta['instance'] not in SPLIT[role] or meta.get('metadata_verified') is not True:
        raise ValueError('Role or reviewed metadata missing')
    if len(m['noisy_files'])!=20 or len(set(m['noisy_files']))!=20: raise ValueError('Need 20 distinct source captures')
    # Restrict paths to selected explicit files; never recurse through data roots.
    if meta['frame_ids']!=list(range(1,21)): raise ValueError('Locked capture indices are 1..20')
    y,x=meta['crop_origin']
    if (y,x)!=(0,0): raise ValueError('v1 locks top-left 512-square crop')
    frames=np.stack([crop(f,m['noisy_key'],m['transpose'],y,x) for f in m['noisy_files']])
    gt=crop(m['gt_file'],m['gt_key'],m['transpose'],y,x)
    meta['source_sha256']=[digest(f) for f in m['noisy_files']+[m['gt_file'],m['metadata_file']]]
    with open(a.out,'xb') as out:
        np.savez(out,frames=frames,gt=gt,metadata=np.array(json.dumps(meta)))

if __name__=='__main__': main()
