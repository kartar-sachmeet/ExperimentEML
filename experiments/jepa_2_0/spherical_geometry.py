"""ERP charts use pixel centers, longitude about the z axis and north at row zero."""
import math
import torch
import torch.nn.functional as F


def pi(u):
    x, y, z = u.unbind(-1)
    lon = torch.atan2(y, x)
    lat = torch.atan2(z, torch.hypot(x, y))
    return torch.stack(((lon / (2 * math.pi) + .5) % 1, .5 - lat / math.pi), -1)


def pi_inv(uv):
    lon, lat = uv.unbind(-1)
    lon = (lon - .5) * (2 * math.pi)
    lat = (.5 - lat) * math.pi
    return torch.stack((lat.cos() * lon.cos(), lat.cos() * lon.sin(), lat.sin()), -1)


def grid(h, w, dtype=torch.float32):
    y, x = torch.meshgrid((torch.arange(h, dtype=dtype) + .5) / h,
                          (torch.arange(w, dtype=dtype) + .5) / w, indexing='ij')
    return pi_inv(torch.stack((x, y), -1))


def rotation(generator, haar=True, dtype=torch.float32):
    q = F.normalize(torch.randn(4 if haar else 3, generator=generator, dtype=dtype), dim=0)
    if not haar:
        half = torch.rand(1, generator=generator, dtype=dtype) * (math.pi / 4)
        q = torch.cat((half.cos(), q * half.sin()))
    a, b, c, d = q
    return torch.stack((1-2*(c*c+d*d), 2*(b*c-a*d), 2*(b*d+a*c),
                        2*(b*c+a*d), 1-2*(b*b+d*d), 2*(c*d-a*b),
                        2*(b*d-a*c), 2*(c*d+a*b), 1-2*(b*b+c*c))).reshape(3, 3)


def transport(rays, student, teacher):
    """Row-vector convention, rays shaped [sites,3] or [batch,sites,3]."""
    return rays @ (student.transpose(-1, -2) @ teacher)


def seam_bilinear(field, uv):
    """Sample BHWC fields at BNC normalized coordinates."""
    b, h, w, c = field.shape
    x, y = uv.unbind(-1)
    x = x.remainder(1) * w - .5
    y = (y * h - .5).clamp(0, h-1)
    i, j = x.floor().long(), y.floor().long()
    batch = torch.arange(b, device=field.device)[:, None]
    def row(jj):
        return torch.lerp(field[batch, jj, i % w], field[batch, jj, (i+1) % w],
                          (x-i).unsqueeze(-1))
    return torch.lerp(row(j), row((j+1).clamp_max(h-1)), (y-j).unsqueeze(-1))


def aligned_target(field, rays):
    return F.layer_norm(seam_bilinear(field, pi(rays)), (field.shape[-1],))


def jacobian(uv, student, teacher, eps=1e-5):
    """Central differences in normalized ERP coordinates with a wrapped x residual."""
    uv = uv.double()
    columns = []
    for step in torch.eye(2, dtype=uv.dtype, device=uv.device) * eps:
        def warp(p):
            return pi(transport(pi_inv(p), student.double(), teacher.double()))
        dx, dy = (warp(uv+step) - warp(uv-step)).unbind(-1)
        columns.append(torch.stack(((dx+.5) % 1 - .5, dy), -1) / (2*eps))
    return torch.stack(columns, -1)


def anisotropy(j):
    a, b = torch.linalg.svdvals(j).unbind(-1)
    return (a/b).log(), (a*b).log()


def solid_angle(rays):
    return torch.linalg.vector_norm(rays[..., :2], dim=-1)


def weighted_loss(loss, visible, rays):
    weights = solid_angle(rays)
    def average(mask):
        w = weights * mask
        return ((loss*w).sum(-1) / w.sum(-1)).mean()
    return average(~visible) + torch.ldexp(average(visible), visible.new_tensor(-1, dtype=torch.int))
