"""Generated-data checks only. This file does not access SIDD or AHDS datasets."""
import importlib.util, json, pathlib, tempfile, unittest
import numpy as np
import pilot

class PilotTests(unittest.TestCase):
    def test_workflow_and_isolation(self):
        rng=np.random.default_rng(246)
        with tempfile.TemporaryDirectory(dir=pathlib.Path(__file__).parent) as td:
            root=pathlib.Path(td); summaries={'calibration':[],'validation':[]}
            # Every 32-wide phase tile has signal support across all nine bins.
            g=np.tile(np.linspace(.06,.94,64), (512,8)).astype(np.float32)
            for role,instances in pilot.SPLIT.items():
                for ident,iso in instances.items():
                    a,b=(.001,2e-5) if iso==100 else (.004,1e-4)
                    frames=np.clip(g+rng.normal(size=(20,512,512))*np.sqrt(a*g+b),0,1).astype(np.float32)
                    meta=dict(instance=ident,iso=iso,representation='SIDD_normalized_mosaic',cfa='RGGB',
                        metadata_verified=True,exposure_seconds=.01,black_level=64,white_level=1023,
                        crop_origin=[0,0],source_sha256=['0'*64],frame_ids=list(range(1,21)),
                        orientation='synthetic_fixture_only',nlf_by_plane=[[a,b]]*4)
                    npz=root/(ident+'.npz'); np.savez(npz,frames=frames,gt=g,metadata=np.array(json.dumps(meta)))
                    if role=='calibration':
                        with self.assertRaises(ValueError): pilot.load_capture(npz,'validation')
                    report=pilot.summarize(npz,role)
                    dst=root/(ident+'.json'); pilot.write_new(dst,report); summaries[role].append(str(dst))
                    self.assertEqual(len(report['diagnostics']),4)
                    npz.unlink()
            model=pilot.fit(summaries['calibration']); mp=root/'model.json'; pilot.write_new(mp,model)
            for key,pars in model['models'].items():
                expected=.001 if key.startswith('100:') else .004
                self.assertLess(abs(pars['affine'][0]/expected-1),.1)
            result=pilot.validate(summaries['validation'],mp)
            self.assertEqual(len(result['rows']),32)
            self.assertFalse(result['physical_calibration_complete'])
            with self.assertRaises(ValueError): pilot.fit(summaries['validation'])
            with self.assertRaises(ValueError): pilot.fit(summaries['calibration']+[summaries['calibration'][0]])
            with self.assertRaises(FileExistsError): pilot.write_new(mp,model)
            model['source_sha256']='changed'; mp2=root/'changed.json'; pilot.write_new(mp2,model)
            with self.assertRaises(ValueError): pilot.validate(summaries['validation'],mp2)

    def test_nonnegative_boundary(self):
        x=np.linspace(.1,.9,9)
        a,b=pilot.nnls2(x,np.ones(9)*.01)
        self.assertGreaterEqual(a,0); self.assertGreaterEqual(b,0)
        self.assertLess(abs(b-.01),1e-9)

if __name__=='__main__': unittest.main(verbosity=2)
