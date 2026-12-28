"""Protection methods. All share one projected sign-gradient loop, so that budget, step count and
step size are identical and a comparison isolates the objective.

    delta <- clip_{|delta| <= eps * m}( delta + alpha * sign( grad J(x + delta) ) )

noise         random sign noise at the same l-inf budget (control; no optimization)
photoguard    encoder attack of Salman et al. (2023): pull E(x+d) towards the latent of a gray image
editshield    latent-displacement + EOT objective of Chen et al. (2024): push E(t(x+d)) from E(x)
consentvision push E_k(T(x+d)) from E_k(x), with the latent space k and the redistribution chain T
              both re-sampled at every step, so the cost per step equals the single-encoder attack

`photoguard` and `editshield` are re-implementations on the distilled SD 1.x encoder, not the
authors' released code.
"""
from dataclasses import dataclass, field
import time
import torch
import torch.nn.functional as F
from ..models import load_encoder, SPACES
from ..preprocessing import quantize
from ..preprocessing.channels import sample_training_chain, editshield_transform


@dataclass
class Config:
    method: str = "consentvision"
    eps: float = 8 / 255
    steps: int = 40
    spaces: tuple = tuple(SPACES)      # surrogate latent spaces (consentvision only)
    eot: bool = True                   # sample redistribution chains (consentvision only)
    mask: bool = True                  # perceptual budget map (consentvision only)
    mask_floor: float = 0.5
    smooth: float = 1.0                # sigma of Gaussian gradient smoothing in px (consentvision only)
    seed: int = 0


def perceptual_mask(x, floor=0.5):
    """Budget map in [floor, 1]: full budget in textured areas, less on smooth skin and sky."""
    y = (x * torch.tensor([.299, .587, .114]).view(1, 3, 1, 1)).sum(1, keepdim=True)
    blur = lambda t: F.avg_pool2d(F.pad(t, (4,) * 4, mode="reflect"), 9, 1)
    sd = (blur(y * y) - blur(y) ** 2).clamp(min=0).sqrt()
    return floor + (1 - floor) * blur((sd / 0.06).clamp(max=1))


def _gauss(t, sigma):
    r = max(1, int(3 * sigma + 0.5))
    k = torch.exp(-torch.arange(-r, r + 1.) ** 2 / (2 * sigma ** 2))
    k = (k / k.sum()).view(1, 1, 1, -1).repeat(3, 1, 1, 1)
    t = F.conv2d(F.pad(t, (r, r, 0, 0), mode="reflect"), k, groups=3)
    return F.conv2d(F.pad(t, (0, 0, r, r), mode="reflect"), k.transpose(2, 3), groups=3)


class Protector:
    def __init__(self, cache=None):
        self.enc = cache if cache is not None else {}

    def encoder(self, k):
        if k not in self.enc:
            self.enc[k] = load_encoder(k)
        return self.enc[k]

    def __call__(self, x, cfg: Config, callback=None):
        """Return (protected 8-bit image tensor, info dict)."""
        t0 = time.perf_counter()
        g = torch.Generator().manual_seed(cfg.seed)
        if cfg.method == "noise":
            d = cfg.eps * (torch.randint(0, 2, x.shape, generator=g).float() * 2 - 1)
            return quantize(x + d), dict(seconds=time.perf_counter() - t0, loss=[])
        spaces = cfg.spaces if cfg.method == "consentvision" else ("sd1",)
        budget = cfg.eps * (perceptual_mask(x, cfg.mask_floor) if cfg.method == "consentvision" and cfg.mask else 1.0)
        with torch.no_grad():
            if cfg.method == "photoguard":
                ref = {"sd1": self.encoder("sd1")(torch.full_like(x, 0.5))}
            else:
                ref = {k: self.encoder(k)(x) for k in spaces}
            scale = {k: ref[k].var().clamp(min=1e-6) for k in ref}
        d = (torch.rand(x.shape, generator=g) * 2 - 1) * budget * 0.5
        order, losses = [], []
        for i in range(cfg.steps):
            if not order:                       # balanced random order over latent spaces
                order = [spaces[j] for j in torch.randperm(len(spaces), generator=g)]
            k = order.pop()
            d = d.detach().requires_grad_()
            z = (x + d).clamp(0, 1)
            if cfg.method == "editshield":
                z = editshield_transform(z, g)
            elif cfg.method == "consentvision" and cfg.eot:
                z = sample_training_chain(z, g)
            j = (self.encoder(k)(z.contiguous(memory_format=torch.channels_last)) - ref[k]).pow(2).mean() / scale[k]
            if cfg.method == "photoguard":
                j = -j
            grad, = torch.autograd.grad(j, d)
            if cfg.method == "consentvision" and cfg.smooth:
                grad = _gauss(grad, cfg.smooth)
            alpha = cfg.eps * 0.25 * (1 - 0.9 * i / cfg.steps)
            d = (d + alpha * grad.sign()).detach()
            d = torch.minimum(torch.maximum(d, -budget * torch.ones_like(d)), budget * torch.ones_like(d))
            losses.append(float(j.detach()))
            if callback:
                callback(i + 1, cfg.steps)
        return quantize(x + d), dict(seconds=time.perf_counter() - t0, loss=losses)
