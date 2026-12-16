import tempfile, pathlib
import numpy as np
import h5py
from scipy.io import savemat
from prepare_crop import crop

with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as d:
    d=pathlib.Path(d); a=np.arange(514*516,dtype=np.float32).reshape(514,516)/(514*516)
    savemat(d/'classic.mat',{'raw':a})
    with h5py.File(d/'hdf.mat','w') as f: f['raw']=a.T
    np.testing.assert_array_equal(crop(d/'classic.mat','raw',False,0,0),a[:512,:512].astype(np.float32))
    np.testing.assert_array_equal(crop(d/'hdf.mat','raw',True,0,0),a[:512,:512].astype(np.float32))
    try: crop(d/'classic.mat','raw',False,8,8)
    except ValueError: pass
    else: raise AssertionError('Short crop was accepted')
print('PASS: generated classic MAT, transposed HDF5 MAT, and short-crop rejection; no SIDD data used.')
