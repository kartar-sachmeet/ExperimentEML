"""Measure existing local CPU and Vulkan backends against the same warm RTX-5 batch."""
import json
import os
from pathlib import Path
import sys
import threading
import time

import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[2]/'eml-core-rs'))
import eml_core_rs as native

p = json.loads((D.parent/'fixtures/wavefront_programs.json').read_text())['rtx_spheres5']
x = np.tile(p['sample_input'],(2048,1))
report = {}
for backend in ('cpu_soa','vulkan'):
    fn = lambda: native.continuous_rtx_render(x,n_spheres=5,backend=backend)
    y = fn()
    finish=threading.Event()
    power=[]
    def sample():
        sensor=next(Path('/sys/class/drm/card3/device/hwmon').glob('hwmon*/power1_average'))
        while not finish.is_set():
            power.append(int(sensor.read_text())/1e6)
            finish.wait(.05)
    meter=threading.Thread(target=sample)
    if backend=='vulkan': meter.start()
    times=[]
    start=time.perf_counter()
    while len(times)<5 or time.perf_counter()-start<2:
        t=time.perf_counter(); fn(); times.append(time.perf_counter()-t)
    finish.set()
    if backend=='vulkan': meter.join()
    g=p['dag_gates']*len(x)*len(times)/sum(times)/1e9
    report[backend]=dict(gates_per_ray=p['dag_gates'],batch=len(x),calls=len(times),
                         full_call_seconds=times,GEML_s=g,max_abs_error=float(np.max(abs(y-p['golden_fp64_output']))),
                         average_gpu_sensor_W=float(np.mean(power)) if power else None,
                         sensor_samples=len(power),GEML_s_per_gpu_sensor_W=g/np.mean(power) if power and np.mean(power)>0 else None)
report['gpu']=native.gpu_info()
(D/'host_reference.json').write_text(json.dumps(report,indent=2)+'\n')
