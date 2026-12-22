"""Reproduce the first AHDS ISO-100 native RAW normalization check.
Public reproducibility adaptation of the accepted PHY-VAL-01C-02R01 cell.
No network transfer, no training, no image or array output.
Run without Python optimization (-O), since scientific gates use assertions.
"""
import argparse
import hashlib
import json
from pathlib import Path
from fractions import Fraction
from importlib.metadata import version
import numpy as np

SOURCE_SHA256 = "046fa3dce0bc8f7872abcb66739991c4bb4e249f2d4ab584f0a5b892449d6c8f"

def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()

def run(source):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled (no -O).")
    source = Path(source)
    if sha(source) != SOURCE_SHA256:
        raise ValueError("Expected exact previously evaluated public DNG capture")
    report = {"task": "PHY-VAL-01C-02R01", "source_sha256": SOURCE_SHA256,
              "noise_fit_performed": False, "independent_test_access": 0,
              "validation_frames_accessed": 0, "optimizer_updates": 0}
    import rawpy,exifread,tifffile
    report['versions']={p:version(p) for p in ['rawpy','ExifRead','numpy','tifffile']}
    assert report['versions']['rawpy']=='0.28.0' and report['versions']['ExifRead']=='3.5.1'
    def rational_values(tag):
        v=tag.value
        vals=list(v) if isinstance(v,(tuple,list,np.ndarray)) else [v]
        if int(tag.dtype) in (5,10):
            assert len(vals)==2*tag.count
            return [Fraction(int(vals[i]),int(vals[i+1])) for i in range(0,len(vals),2)]
        return [Fraction(str(x)) for x in vals]
    def tag_value(pg,name):
        t=pg.tags.get(name);assert t is not None,name;return t.value
    with tifffile.TiffFile(source) as tf:
        pg=tf.pages[0];assert tuple(pg.shape)==(3000,5328)
        iso=int(tag_value(pg,'ISOSpeedRatings')); exposure=rational_values(pg.tags['ExposureTime']); assert exposure==[Fraction(1,100)] and iso==100
        model=str(tag_value(pg,'Model'));assert model=='SM-G925I'
        active=list(tag_value(pg,'ActiveArea'));assert active==[0,0,3000,5328]
        assert int(tag_value(pg,'Orientation'))==1
        assert list(tag_value(pg,'BlackLevelRepeatDim'))==[2,2]
        black=rational_values(pg.tags['BlackLevel']);assert len(black)==4
        white=rational_values(pg.tags['WhiteLevel']);assert len(white) in (1,4)
        if len(white)==1:white*=4
        assert list(tag_value(pg,'CFARepeatPatternDim'))==[2,2]
        cfa_ids=list(tag_value(pg,'CFAPattern'));plane=list(tag_value(pg,'CFAPlaneColor'));cfa=''.join('RGB'[plane[i]] for i in cfa_ids);assert cfa=='GRBG'
        for name in ('BlackLevelDeltaH','BlackLevelDeltaV'):
            if pg.tags.get(name) is not None:assert all(x==0 for x in rational_values(pg.tags[name])),name
        if pg.tags.get('LinearizationTable') is not None:
            table=np.asarray(pg.tags['LinearizationTable'].value);assert np.array_equal(table,np.arange(len(table)))
        # Stage-2 GainMap metadata may be present. The approved experiment is native DN,
        # not a corrected radiance image. Admit only gain maps (ID 9), and do NOT apply.
        import struct
        opcode_records=[]
        for name in ('OpcodeList1','OpcodeList2','OpcodeList3'):
            tag=pg.tags.get(name)
            if tag is None:continue
            blob=bytes(tag.value);assert len(blob)>=4
            count=struct.unpack_from('>I',blob,0)[0];assert count<=128
            pos=4
            for _ in range(count):
                assert pos+16<=len(blob)
                ident,ver,flags,length=struct.unpack_from('>4I',blob,pos);pos+=16
                assert pos+length<=len(blob)
                opcode_records.append({'tag':name,'id':ident,'version_hex':format(ver,'08x'),'flags':flags,'payload_bytes':length,'payload_sha256':hashlib.sha256(blob[pos:pos+length]).hexdigest(),'applied':False})
                pos+=length
            assert pos==len(blob)
        report['native_dn_opcode_policy']={'records':opcode_records,'mode':'native pre-opcode mosaic; no spatial gain correction; no physical-radiance claim'}
        assert all(r['tag']=='OpcodeList2' and r['id']==9 for r in opcode_records), 'Unknown or non-GainMap DNG opcode'
        native=pg.asarray()[:512,:512].copy()
        nlf=list(tag_value(pg,'NoiseProfile'))
        report['dng_metadata']={'iso':iso,'exposure_seconds':str(exposure[0]),'model':model,'active_area':active,'default_crop_origin':list(tag_value(pg,'DefaultCropOrigin')),'cfa':cfa,'black_phase_rationals':[str(x) for x in black],'white_phase_rationals':[str(x) for x in white],'noise_profile_embedded_not_fitted':nlf}
    with source.open('rb') as f: tags=exifread.process_file(f,details=True)
    assert int(str(tags['Image ISOSpeedRatings']))==iso
    assert Fraction(str(tags['Image ExposureTime']))==exposure[0]
    with rawpy.imread(str(source)) as raw:
        sizes=raw.sizes;assert (sizes.top_margin,sizes.left_margin)==(0,0) and sizes.flip==0
        assert raw.raw_image_visible.shape==(3000,5328)
        dn=raw.raw_image_visible[:512,:512].copy(); colors=raw.raw_colors_visible[:512,:512].copy()
        desc=raw.color_desc.decode('ascii'); phase=colors[:2,:2];assert len(set(phase.ravel()))==4
        assert np.array_equal(colors,np.tile(phase,(256,256)))
        assert ''.join(desc[i] for i in phase.ravel())==cfa
        assert np.array_equal(native,dn),'TIFF vs LibRaw native DN mismatch'
        b=np.zeros(4,dtype=np.float64);w=np.zeros(4,dtype=np.float64)
        for i,k in enumerate(phase.ravel()): b[k]=float(black[i]);w[k]=float(white[i])
        assert np.array_equal(b,np.asarray(raw.black_level_per_channel))
        rw=raw.camera_white_level_per_channel
        assert np.array_equal(w,np.asarray(rw if rw is not None else [raw.white_level]*4))
        assert np.all(w>b)
        libiso=float(raw.other.iso_speed);libsh=float(raw.other.shutter_speed)
        assert libiso in (0.0,float(iso)) and abs(libsh-float(exposure[0]))<1e-7
        report['decoder_metadata']={'iso_speed':libiso,'iso_unavailable_zero':libiso==0,'shutter':libsh,'phase_indices':phase.tolist(),'color_desc':desc,'black':b.tolist(),'white':w.tolist(),'native_decode_agreement':True}
    # Original normalization formula (no clipping, demosaic, white balance, or remapping).
    x64=(dn.astype(np.float64)-b[colors])/(w[colors]-b[colors]);x=x64.astype(np.float32)
    independent=np.empty_like(x); phase_rows=[]
    for row in range(2):
        for col in range(2):
            d=dn[row::2,col::2];k=int(phase[row,col]);y=(d.astype(np.float64)-float(black[2*row+col]))/float(white[2*row+col]-black[2*row+col]);independent[row::2,col::2]=y.astype(np.float32)
            phase_rows.append({'row':row,'col':col,'phase_index':k,'color':desc[k],'count':int(d.size),'min_dn':int(d.min()),'max_dn':int(d.max()),'mean_dn':float(d.mean()),'below_black':int((d<b[k]).sum()),'at_black':int((d==b[k]).sum()),'at_or_above_white':int((d>=w[k]).sum())})
    assert np.array_equal(x,independent) and np.isfinite(x).all()
    recovered=np.rint(x.astype(np.float64)*(w[colors]-b[colors])+b[colors]).astype(dn.dtype)
    assert np.array_equal(recovered,dn)
    report.update(status='PASS_FIRST_REAL_NORMALIZATION',metadata_verified=True,normalized_pixels=int(x.size),crop_origin=[0,0],crop_shape=list(x.shape),normalization_min=float(x.min()),normalization_max=float(x.max()),float32_max_abs_rounding=float(np.max(np.abs(x64-x))),direct_phase_check='EXACT',dn_roundtrip='EXACT',phase_statistics=phase_rows,source_sha256_readback=sha(source),sample_admission='NORMALIZATION_ACCEPTED_NOT_NOISE_FIT')
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dng", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.dng), indent=2, sort_keys=True, allow_nan=False))
