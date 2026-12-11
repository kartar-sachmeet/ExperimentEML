import unittest

import numpy as np

from eml.verlet_compile import compile_verlet


class VerletCompilation(unittest.TestCase):
    def compare(self, text, force, *, periodic=True, fast=True, n=17, dt=.05, steps=73):
        plan = compile_verlet(text, n, dt, steps, periodic=periodic)
        self.assertEqual(plan.angles is not None, fast, plan.reason)
        q, v = np.random.default_rng(31).normal(0, .1, size=(2, n))
        actual = plan.run(q, v)
        def accel(t):
            l, r = np.r_[q[-1], q[:-1]], np.r_[q[1:], q[0]]
            if not periodic:
                l[0] = r[-1] = 0
            return force(l, q, r, np.arange(n), t)
        for i in range(steps):
            v += dt/2 * accel(i*dt)
            q += dt*v
            v += dt/2 * accel((i+1)*dt)
        np.testing.assert_allclose(actual, (q, v), atol=2e-12, rtol=2e-12)

    def test_modes(self):
        for n in (1, 2, 17, 32):
            for steps in (0, 1, 73):
                self.compare('right-(center+center)+left',
                             lambda l,q,r,i,t: l+r-2*q, n=n, steps=steps)
        self.compare('3*(left+right)-6.125*center',
                     lambda l,q,r,i,t: 3*(l+r)-6.125*q, dt=-.05)

    def test_fallback(self):
        for text, fn in [
            ('right-left', lambda l,q,r,i,t: r-l),
            ('left+right-2*center + center*center', lambda l,q,r,i,t: l+r-2*q+q*q),
            ('time*center', lambda l,q,r,i,t: t*q),
            ('site*center', lambda l,q,r,i,t: i*q),
            ('left+right-2*center+1', lambda l,q,r,i,t: l+r-2*q+1),
        ]:
            self.compare(text, fn, fast=False)
        self.compare('left+right-2*center', lambda l,q,r,i,t: l+r-2*q,
                     periodic=False, fast=False)
        self.compare('left+right-2*center', lambda l,q,r,i,t: l+r-2*q,
                     n=16, dt=1., fast=False, steps=4)
        self.assertRaises(ValueError, compile_verlet('center*center', 3, .1, 2).compile_eml_phase,
                          None, None)

    def test_invalid_expression(self):
        for expr in ['time + missing', 'left.real', 'right + f()', 'left[0]']:
            with self.assertRaises(ValueError):
                compile_verlet(expr, 3, .05, 1)
