"""PHY-VAL-01A v1: bounded NumPy RAW-noise pilot; never imports AHDS or torch."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import numpy as np

VERSION = 'PHY-VAL-01A-v1'
CAL = {'0008_001_S6_00100_00100_5500_N':100,
       '0014_001_S6_03200_01250_3200_N':3200,
       '0051_002_S6_00100_00060_5500_N':100}
VAL = {'0060_003_S6_00100_00100_4400_L':100,
       '0062_003_S6_03200_02500_4400_L':3200}
SPLIT = {'calibration':CAL,'validation':VAL}

def digest(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def write_new(path,obj):
    with open(path,'x',encoding='utf-8') as f:
        json.dump(obj,f,indent=2,allow_nan=False)

def load_capture(path, role):
    # Prepared, bounded crops only; no pickle, arbitrary datasets, or automatic downloads.
    with np.load(path,allow_pickle=False) as d:
        meta=json.loads(str(d['metadata'].item()))
        ident=meta['instance']
        if ident not in SPLIT[role]: raise ValueError('Instance is not in locked role')
        if meta['iso']!=SPLIT[role][ident]: raise ValueError('ISO mismatch')
        if meta['representation']!='SIDD_normalized_mosaic': raise ValueError('Unverified representation')
        if meta['cfa'] not in ['RGGB','BGGR','GRBG','GBRG']: raise ValueError('Unknown Bayer order')
        if meta.get('metadata_verified') is not True: raise ValueError('Metadata review required')
        for k in ['exposure_seconds','black_level','white_level','crop_origin','source_sha256','frame_ids','orientation']:
            if k not in meta: raise ValueError('Missing metadata: '+k)
        if not isinstance(meta['exposure_seconds'],(int,float)) or not np.isfinite(meta['exposure_seconds']) or meta['exposure_seconds']<=0:
            raise ValueError('Invalid exposure metadata')
        black=np.asarray(meta['black_level'],dtype=float); white=np.asarray(meta['white_level'],dtype=float)
        if not np.isfinite(black).all() or not np.isfinite(white).all() or not np.all(white>black):
            raise ValueError('Invalid black/white metadata')
        if not meta['orientation']: raise ValueError('Missing orientation')
        if meta['frame_ids']!=list(range(1,21)): raise ValueError('Need locked capture indices 1..20')
        if any(int(x)%2 for x in meta['crop_origin']): raise ValueError('Crop must preserve CFA phase')
        if not meta['source_sha256'] or any(len(s)!=64 for s in meta['source_sha256']): raise ValueError('Missing source hashes')
        frames=np.asarray(d['frames'],dtype=np.float64)
        gt=np.asarray(d['gt'],dtype=np.float64)
    if frames.shape!=(20,512,512) or gt.shape!=(512,512): raise ValueError('Expected bounded 20 x 512 x 512 mosaic and GT')
    if not np.isfinite(frames).all() or not np.isfinite(gt).all(): raise ValueError('Nonfinite input')
    if frames.min()<0 or frames.max()>1 or gt.min()<0 or gt.max()>1: raise ValueError('Normalization mismatch')
    return frames,gt,meta

def summarize(path,role):
    frames,gt,meta=load_capture(path,role)
    cells=[]; diagnostics=[]
    for plane,(r,c) in enumerate([(0,0),(0,1),(1,0),(1,1)]):
        f=frames[:,r::2,c::2]; g=gt[r::2,c::2]
        mean=f.mean(axis=0); var=f.var(axis=0,ddof=1)
        # Primary mask is reference-only: never censor pixels by observed noisy values.
        valid=(g>=.05)&(g<=.95)
        delta=np.diff(f,axis=0)
        pair_var=(delta**2).mean(axis=0)/2
        residual=f-g
        temporal=f-mean
        z=temporal[:,valid]/np.sqrt(np.maximum(var[valid],1e-12))
        def corr(a,b):
            aa=a.reshape(-1); bb=b.reshape(-1)
            return float(np.corrcoef(aa,bb)[0,1]) if aa.std()>0 and bb.std()>0 else None
        diagnostics.append({'plane':plane,'cfa':meta['cfa'][plane],
            'reference_valid_fraction':float(valid.mean()),
            'clipped_fraction':float(((f==0)|(f==1)).mean()),
            'primary_bin_clipped_fraction':float(((f[:,valid]==0)|(f[:,valid]==1)).mean()) if valid.any() else None,
            'temporal_mean_range':float(np.ptp(f.mean(axis=(1,2)))),
            'mean_gt_bias':float((mean-g)[valid].mean()) if valid.any() else None,
            'temporal_sd':float(np.sqrt(var[valid].mean())) if valid.any() else None,
            'temporal_residual_skew':float(np.mean(z**3)) if valid.any() else None,
            'temporal_residual_fourth_moment':float(np.mean(z**4)) if valid.any() else None,
            'temporal_residual_abs_gt3_fraction':float(np.mean(np.abs(z)>3)) if valid.any() else None,
            'same_plane_horizontal_correlation':corr(temporal[:,:,:-1],temporal[:,:,1:]),
            'same_plane_vertical_correlation':corr(temporal[:,:-1,:],temporal[:,1:,:]),
            'lag1_temporal_correlation':corr(temporal[:-1],temporal[1:]),
            'pair_to_temporal_variance':float(pair_var[valid].mean()/var[valid].mean()) if valid.any() and var[valid].mean()>0 else None})
        for y in range(0,256,32):
            for x in range(0,256,32):
                s=np.s_[y:y+32,x:x+32]; gg=g[s]; vv=var[s]; pp=pair_var[s]
                for bin_id in range(9):
                    lo=.05+.1*bin_id; hi=lo+.1
                    m=(gg>=lo)&(gg<hi)
                    if m.sum()<64: continue
                    cells.append({'instance':meta['instance'],'iso':meta['iso'],'plane':plane,
                        'tile':f'{y}:{x}','bin':bin_id,'n':int(m.sum()),
                        'signal':float(gg[m].mean()),'variance':float(vv[m].mean()),
                        'pair_variance':float(pp[m].mean()),
                        'bias':float((mean[s]-gg)[m].mean())})
    return {'version':VERSION,'source_sha256':digest(__file__),'role':role,'instance':meta['instance'],
            'input_sha256':digest(path),'metadata':meta,'cells':cells,'diagnostics':diagnostics}

def nnls2(x,y):
    a=np.column_stack([x,np.ones_like(x)])
    v=np.linalg.lstsq(a,y,rcond=None)[0]
    candidates=[np.array([0,max(0,y.mean())]),np.array([max(0,float(x@y/(x@x))),0])]
    if (v>=0).all(): candidates.append(v)
    return min(candidates,key=lambda z:np.mean((a@z-y)**2)).tolist()

def read_summaries(paths,role):
    docs=[json.loads(Path(p).read_text()) for p in paths]
    ids=[d['instance'] for d in docs]
    if len(ids)!=len(set(ids)) or set(ids)!=set(SPLIT[role]): raise ValueError('Require exact locked instance set once each')
    if any(d['role']!=role or d['version']!=VERSION for d in docs): raise ValueError('Role/version mismatch')
    if any(d['source_sha256']!=digest(__file__) for d in docs): raise ValueError('Source changed since summaries')
    return docs

def fit(paths):
    docs=read_summaries(paths,'calibration'); models={}
    for iso in [100,3200]:
        for plane in range(4):
            cells=[c for d in docs for c in d['cells'] if c['iso']==iso and c['plane']==plane]
            bins=[]
            for b in range(9):
                cc=[c for c in cells if c['bin']==b]
                if cc: bins.append((np.mean([c['signal'] for c in cc]),np.mean([c['variance'] for c in cc])))
            if len(bins)<5: raise ValueError('Insufficient signal support; do not relax after viewing validation')
            x,y=np.asarray(bins).T
            models[f'{iso}:{plane}']={'affine':nnls2(x,y),'constant':float(y.mean()),'bins':len(bins)}
    return {'version':VERSION,'variant':'normalized-affine-v1','source_sha256':digest(__file__),
            'calibration_summaries':{Path(p).name:digest(p) for p in paths},'models':models,
            'interpretation':'Signal-domain empirical fit only; no inferred electron or ADC parameters.'}

def validate(paths,modelpath):
    docs=read_summaries(paths,'validation'); model=json.loads(Path(modelpath).read_text())
    if model['version']!=VERSION: raise ValueError('Model version mismatch')
    if model['source_sha256']!=digest(__file__): raise ValueError('Pilot changed since fit')
    rng=np.random.default_rng(101); rows=[]
    for d in docs:
        for plane in range(4):
            cc=[c for c in d['cells'] if c['plane']==plane and c['variance']>0]
            if len({c['bin'] for c in cc})<5: raise ValueError('Validation support insufficient')
            key=f"{d['metadata']['iso']}:{plane}"; pars=model['models'][key]
            x=np.array([c['signal'] for c in cc]); v=np.array([c['variance'] for c in cc])
            predictions={'frozen_ahds_moment':x/10000+(3/10000)**2+1/(12*4095**2),
                         'calibrated_affine':pars['affine'][0]*x+pars['affine'][1],
                         'constant_gaussian':np.full_like(x,pars['constant'])}
            nlf=d['metadata'].get('nlf_by_plane')
            if nlf is not None:
                if len(nlf)!=4 or len(nlf[plane])!=2 or min(nlf[plane])<0: raise ValueError('Invalid NLF')
                predictions['metadata_nlf']=nlf[plane][0]*x+nlf[plane][1]
            tiles=sorted({c['tile'] for c in cc})
            indices=[np.array([i for i,c in enumerate(cc) if c['tile']==t]) for t in tiles]
            for name,p in predictions.items():
                e=np.abs(np.log(np.maximum(p,1e-12)/v))
                # Equal spatial-tile weighting; resampling whole tiles preserves within-tile bins.
                te=np.array([e[ii].mean() for ii in indices])
                boots=np.mean(rng.choice(te,size=(1000,len(te)),replace=True),axis=1)
                ratios=p/v
                rows.append({'instance':d['instance'],'plane':plane,'model':name,
                    'tiles':len(tiles),'mean_abs_log_variance_ratio':float(te.mean()),
                    'tile_bootstrap_95_ci':np.quantile(boots,[.025,.975]).tolist(),
                    'median_predicted_to_measured_variance':float(np.median(ratios)),
                    'fraction_cells_within_25_percent':float(((ratios>=.8)&(ratios<=1.25)).mean())})
    return {'version':VERSION,'model_sha256':digest(modelpath),
        'validation_summaries':{Path(p).name:digest(p) for p in paths},'rows':rows,
        'status':'descriptive_only_pending_diagnostics_and_full_protocol_review',
        'uncertainty_scope':'Conditional spatial-tile intervals; one held-out scene, no population CI.',
        'physical_calibration_complete':False}

def demo(out):
    """Synthetic estimator check, explicitly not SIDD validation."""
    rng=np.random.default_rng(42); x=np.linspace(.05,.95,100000)
    a,b=.001,2e-5
    f=x+rng.normal(size=(20,len(x)))*np.sqrt(a*x+b)
    v=f.var(axis=0,ddof=1); xx=[]; yy=[]
    for lo in np.arange(.05,.95,.1):
        m=(x>=lo)&(x<lo+.1); xx.append(x[m].mean()); yy.append(v[m].mean())
    estimate=nnls2(np.array(xx),np.array(yy))
    assert abs(estimate[0]/a-1)<.05 and abs(estimate[1]/b-1)<.25
    assert set(CAL).isdisjoint(VAL)
    assert {x.split('_')[1] for x in CAL}.isdisjoint({x.split('_')[1] for x in VAL})
    write_new(out,{'execution':'synthetic_estimator_self_check','sidd_data_used':False,
        'known_coefficients':[a,b],'estimated_coefficients':estimate,'passed':True,
        'python':platform.python_version(),'numpy':np.__version__,'source_sha256':digest(__file__)})

def main():
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='cmd',required=True)
    d=s.add_parser('self-check'); d.add_argument('--out',required=True)
    d=s.add_parser('summarize'); d.add_argument('--role',choices=list(SPLIT),required=True); d.add_argument('--input',required=True); d.add_argument('--out',required=True)
    d=s.add_parser('fit'); d.add_argument('--summaries',nargs='+',required=True); d.add_argument('--out',required=True)
    d=s.add_parser('validate'); d.add_argument('--summaries',nargs='+',required=True); d.add_argument('--model',required=True); d.add_argument('--out',required=True)
    a=p.parse_args()
    if a.cmd=='self-check': demo(a.out)
    elif a.cmd=='summarize': write_new(a.out,summarize(a.input,a.role))
    elif a.cmd=='fit': write_new(a.out,fit(a.summaries))
    else: write_new(a.out,validate(a.summaries,a.model))

if __name__=='__main__': main()
