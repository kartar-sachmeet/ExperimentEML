import json
from pathlib import Path
import unittest
import numpy as np
from world import world,dataset,tokenize
from benchmark import recall,signature
from core import HardwareTokenFormat, sphere, EMLTokenProcessor, AlignmentOperator

class TestResearch(unittest.TestCase):
    def test_boolean(self):
        b=np.eye(2)
        self.assertEqual(recall(b,b[::-1],2)[0],0)
        np.testing.assert_equal(b[::-1][::-1],b)

    def test_ties(self):
        for seed in [1,2]:
            np.testing.assert_allclose(recall(np.ones((64,3)),np.eye(64,3)*0,seed),
                                       np.array([1,5,10])/64)
            self.assertEqual(recall(np.eye(12),np.eye(12),seed)[0],1)

    def test_splits(self):
        union=set()
        for seed in [17,31,53,71]:
            r,n=world(seed)
            self.assertEqual(n,192)
            self.assertFalse(set(map(tuple,r[:n,:4]))&set(map(tuple,r[n:,:4])))
            union.update(map(tuple,r[n:]))
        self.assertEqual(len(union),256)

    def test_collisions(self):
        r,n,raw,tok,x=dataset(17)
        for m,k in dict(image=128,video=256,text=256,symbol=256,audio=16).items():
            for v in [raw[m],x[m]]:
                self.assertEqual(signature(v,r)['distinct'],k)
            np.testing.assert_equal(tokenize(raw[m][-1]).pool(),x[m][-1])
            self.assertEqual(len({len(t.tokens) for t in tok[m]}),1)

    def test_geometry(self):
        z=np.array([[0.,0.],[1.,1.],[1e10,0.]])
        np.testing.assert_allclose(np.linalg.norm(sphere(z),axis=1),1)
        self.assertEqual(sphere(z)[-1,-1],1.)
        self.assertNotEqual(sphere(z)[-1,0],0.)
        np.testing.assert_allclose(EMLTokenProcessor()(z[:2]),np.exp(z[:2])-np.log(np.e))
        self.assertEqual((1e18+1.)-1e18,0.)

    def test_hw(self):
        f=HardwareTokenFormat()
        self.assertLess(f.address(151935)+1535,0x20000000)
        with self.assertRaises(ValueError): f.address(151936)
        a=np.linspace(-1,1,1536)
        q=np.frombuffer(f.pack(a),'<i8')/2**32
        self.assertLessEqual(np.max(abs(a-q)),2**-33)
        for z in [a[:-1],a+np.nan,a+2**32]:
            with self.assertRaises(ValueError): f.pack(z)

    def test_ridge(self):
        a=np.eye(8)
        z=AlignmentOperator(a,a[::-1])(a)
        self.assertEqual(recall(z,a[::-1],1)[0],1)

    def test_records(self):
        runs=json.loads(Path('results.json').read_text())
        self.assertEqual(len(runs),8)
        for run in runs:
            a=run['arms']
            self.assertLessEqual(a['D']['forward'][0],.5)
            self.assertLessEqual(a['D_audio']['forward'][0],.125)
            self.assertAlmostEqual(a['H_length']['forward'][0],1/64)
            self.assertLess(run['audit']['anchor']['16']['error'],1e-10)
            self.assertAlmostEqual(run['audit']['anchor']['15']['error'],1.)
            self.assertLess(run['audit']['reflection_max'],1e-12)
            self.assertLess(run['audit']['signed_log_gap'],1e-12)
