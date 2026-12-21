"""Seeded, camera-centered analytic scenes. Distances are in meters."""
from functools import lru_cache
import numpy as np
import torch
from .spherical_geometry import grid

CLASSES = ('floor', 'ceiling or sky', 'wall', 'sphere', 'pillar', 'box')
PALETTE = np.array([[.58,.34,.17], [.50,.72,.88], [.72,.68,.49],
                    [.84,.23,.19], [.24,.67,.38], [.46,.31,.74]])


@lru_cache(maxsize=16)
def directions(h, w):
    return grid(h, w).numpy()


def trace(seed, rays):
    rng = np.random.default_rng(seed)
    u = rays.astype(np.float64)
    safe = np.where(abs(u) < 1e-12, 1e-12, u)
    room = rng.uniform([4,4,2.7], [6,6,3.8])
    dist = room / abs(safe)
    if seed % 2:  # Open courtyard with a finite sky dome beyond its low walls.
        dist[..., 2] = np.where(u[..., 2] > 0, np.inf, dist[..., 2])
        for axis in (0, 1):
            dist[..., axis] = np.where(dist[..., axis]*u[..., 2] > 1.8, np.inf, dist[..., axis])
    axis = dist.argmin(-1)
    hit = dist.min(-1)
    sky = ~np.isfinite(hit)
    hit[sky] = 18
    normal = -np.eye(3)[axis] * np.sign(safe)
    normal[sky] = -u[sky]
    label = np.where(sky, 1, np.where(axis == 2, (u[...,2] > 0).astype(int), 2))
    instance = np.zeros_like(label)

    def add(t, n, semantic, object_id):
        keep = (t > 0) & (t < hit)
        hit[keep], normal[keep] = t[keep], n[keep]
        label[keep], instance[keep] = semantic, object_id

    for num, base in enumerate(([.45,.12,1.9], [.32,-.3,-1.8], [2,1,.4])):
        center = base + rng.uniform(-.15,.15,3)
        radius = rng.uniform(.52,.76)
        proj = u @ center
        disc = proj**2 - (center @ center-radius**2)
        t = proj - np.sqrt(disc.clip(0))
        add(np.where(disc >= 0,t,np.inf), (t[...,None]*u-center)/radius, 3, num+1)

    for num, base in enumerate(([-2.5,0,0], [1.2,-2,.5])):
        center = base + rng.uniform(-.2,.2,3)
        extent = rng.uniform(.65,.95,3)
        a, b = (center-extent)/safe, (center+extent)/safe
        near, far = np.minimum(a,b), np.maximum(a,b)
        t = near.max(-1)
        n = -np.eye(3)[near.argmax(-1)] * np.sign(safe)
        add(np.where(t <= far.min(-1), t, np.inf), n, 5, 4+num)

    center = rng.uniform([-.5,1.5],[.5,2.4])
    radial = (u[...,:2]**2).sum(-1).clip(1e-12)
    proj = u[...,:2] @ center
    radius = rng.uniform(.45,.7)
    disc = proj**2-radial*(center@center-radius**2)
    t = (proj-np.sqrt(disc.clip(0)))/radial
    n = np.zeros_like(u)
    n[...,:2] = (t[...,None]*u[...,:2]-center)/radius
    add(np.where((disc>=0)&(abs(t*u[...,2])<2.1),t,np.inf),n,4,6)
    for side in (-1,1):
        t = side*2.1/safe[...,2]
        cap = ((t[...,None]*u[...,:2]-center)**2).sum(-1) <= radius**2
        add(np.where(cap,t,np.inf), np.broadcast_to([0,0,side],u.shape),4,6)

    pos = hit[...,None]*u
    palette = (PALETTE+rng.uniform(-.10,.10,PALETTE.shape)).clip(.03,.97)
    light = .81+.16*(normal @ np.array([.36,-.48,.8]))
    texture = .085*np.sin(pos @ rng.uniform(1,4,3)) + .045*np.cos(pos @ rng.uniform(2,5,3))
    rgb = (palette[label]*light[...,None]+texture[...,None]).clip(0,1)
    return dict(rgb=rgb, depth=hit, normal=normal, semantic=label, instance=instance)


def render_image(seed, frame, height):
    """RGB-only entry point for unlabeled training presentations."""
    rgb = trace(seed, directions(height,2*height) @ frame.numpy().T)['rgb']
    return torch.from_numpy(rgb.astype(np.float32)).permute(2,0,1)


def render(seed, frame, height=16, patch=4):
    """Supervise patch centers by an independent intersection at each center ray."""
    if height % patch:
        raise ValueError("height must be divisible by patch size")
    frame = frame.detach().numpy()
    def view(h):
        return trace(seed, directions(h,2*h) @ frame.T)
    pixels = view(height)
    patches = view(height//patch)
    rgb = pixels['rgb']
    rng = np.random.default_rng(seed+17001)
    drops = rng.random(rgb.shape[:2]) > .965
    rain = drops.astype(float)
    for row in range(1,4):
        rain[row:] += np.roll(drops[:-row], row//2, axis=1)/(row+1)
    transmission = np.exp(-.11*pixels['depth'][...,None])
    degraded = (rgb*transmission+.84*(1-transmission)+.16*rain[...,None]
                + rng.normal(0,.035,rgb.shape)).clip(0,1)
    def tensor(x):
        return torch.from_numpy(x.astype(np.int64 if x.dtype.kind=='i' else np.float32))
    return dict(image=tensor(rgb).permute(2,0,1), degraded=tensor(degraded).permute(2,0,1),
                pixels={k:tensor(v) for k,v in pixels.items()},
                patches={k:tensor(v) for k,v in patches.items()})


def pair(seed, student, teacher, height=16):
    return render(seed, student, height), render(seed, teacher, height*3//2)
