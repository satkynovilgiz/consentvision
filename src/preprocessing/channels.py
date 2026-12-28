"""Redistribution channels.

`CHANNELS` are the *evaluation* operators: real codecs (libjpeg, libwebp via Pillow) and Pillow
resampling. They are simulations of ordinary sharing; no platform publishes its exact pipeline, so
none is claimed to equal a specific service. `sample_training_chain` is the separate differentiable
approximation used while optimising a perturbation.
"""
import io, math
import torch
import torch.nn.functional as F
from PIL import Image
from . import to_pil, to_tensor


def _codec(im, fmt, q):
    b = io.BytesIO()
    im.save(b, fmt, quality=q)
    b.seek(0)
    return Image.open(b).convert("RGB")


def _rescale(im, s, up=Image.BICUBIC, down=Image.LANCZOS):
    w, h = im.size
    return im.resize((round(w * s), round(h * s)), down).resize((w, h), up)


def _screenshot(im):
    """Displayed at 1.37x with a sub-pixel offset, captured losslessly, later resized back."""
    w, h = im.size
    W, H = round(w * 1.37), round(h * 1.37)
    shown = im.transform((W, H), Image.AFFINE, (w / W, 0, 0.35, 0, h / H, 0.35), Image.BILINEAR)
    return shown.resize((w, h), Image.LANCZOS)


CHANNELS = {
    "none": lambda im: im,
    "jpeg75": lambda im: _codec(im, "JPEG", 75),
    "jpeg50": lambda im: _codec(im, "JPEG", 50),
    "webp75": lambda im: _codec(im, "WEBP", 75),
    "upload": lambda im: _codec(_rescale(im, 0.6), "JPEG", 75),
    "screenshot": lambda im: _codec(_screenshot(im), "JPEG", 85),
    "chain2": lambda im: CHANNELS["upload"](CHANNELS["screenshot"](CHANNELS["upload"](im))),
}
CHANNEL_LABELS = {"none": "No processing", "jpeg75": "JPEG q75", "jpeg50": "JPEG q50", "webp75": "WebP q75",
                  "upload": "Upload (0.6x + q75)", "screenshot": "Screenshot (+ q85)",
                  "chain2": "Upload, screenshot, re-upload"}


def apply_channel(x, name):
    return to_tensor(CHANNELS[name](to_pil(x)))


# ---------------------------------------------------------------- differentiable JPEG
_LQ = torch.tensor([16,11,10,16,24,40,51,61,12,12,14,19,26,58,60,55,14,13,16,24,40,57,69,56,14,17,22,29,51,87,80,62,
    18,22,37,56,68,109,103,77,24,35,55,64,81,104,113,92,49,64,78,87,103,121,120,101,72,92,95,98,112,100,103,99.]).view(8, 8)
_CQ = torch.full((8, 8), 99.)
_CQ[:4, :4] = torch.tensor([[17, 18, 24, 47], [18, 21, 26, 66], [24, 26, 56, 99], [47, 66, 99, 99.]])
_D = torch.tensor([[(math.sqrt(1 / 8) if k == 0 else 0.5) * math.cos((2 * n + 1) * k * math.pi / 16)
                    for n in range(8)] for k in range(8)])
_YCC = torch.tensor([[.299, .587, .114], [-.168736, -.331264, .5], [.5, -.418688, -.081312]])
_RGB = torch.linalg.inv(_YCC)


def _ste_round(x):
    return x + (x.round() - x).detach()


def _blockdct_q(c, table):
    b, _, h, w = c.shape
    ph, pw = -h % 8, -w % 8
    c = F.pad(c, (0, pw, 0, ph), mode="replicate")
    H, W = c.shape[-2:]
    t = c.view(b, H // 8, 8, W // 8, 8).transpose(2, 3)
    q = _ste_round((_D @ t @ _D.T) / table) * table
    return (_D.T @ q @ _D).transpose(2, 3).reshape(b, 1, H, W)[..., :h, :w]


def diff_jpeg(x, quality):
    """JPEG (4:2:0) with straight-through rounding; forward pass matches the codec's quantisation."""
    s = 5000 / quality if quality < 50 else 200 - 2 * quality
    lq, cq = [((t * s + 50) / 100).floor().clamp(1, 255) for t in (_LQ, _CQ)]
    y = torch.einsum("ij,bjhw->bihw", _YCC, x * 255)
    Y = _blockdct_q(y[:, :1] - 128, lq) + 128
    C = F.avg_pool2d(y[:, 1:], 2)
    C = torch.cat([_blockdct_q(C[:, i:i + 1], cq) for i in (0, 1)], 1)
    C = F.interpolate(C, scale_factor=2, mode="bilinear", align_corners=False)
    return (torch.einsum("ij,bjhw->bihw", _RGB, torch.cat([Y, C], 1)) / 255).clamp(0, 1)


def _u(g, a, b):
    return a + (b - a) * torch.rand((), generator=g).item()


def sample_training_chain(x, g):
    """One random differentiable redistribution chain: identity, or resize and/or JPEG, once or twice."""
    if _u(g, 0, 1) < 0.2:
        return x
    for _ in range(1 + int(_u(g, 0, 1) < 0.3)):
        if _u(g, 0, 1) < 0.6:
            h, w = x.shape[-2:]
            s = _u(g, 0.5, 1.0)
            mode = "bicubic" if _u(g, 0, 1) < 0.5 else "bilinear"
            x = F.interpolate(x, (round(h * s), round(w * s)), mode=mode, antialias=True, align_corners=False)
            x = F.interpolate(x, (h, w), mode=mode, align_corners=False).clamp(0, 1)
        if _u(g, 0, 1) < 0.8:
            x = diff_jpeg(x, int(_u(g, 50, 96)))
    return x


def editshield_transform(x, g):
    """Transform set described for EditShield: Gaussian smoothing, small rotation, centre crop."""
    import torchvision.transforms.functional as T
    k = int(_u(g, 0, 3))
    if k == 0:
        return T.gaussian_blur(x, 5, 1.5)
    if k == 1:
        return T.rotate(x, _u(g, -5, 5), T.InterpolationMode.BILINEAR)
    h, w = x.shape[-2:]
    c = T.center_crop(x, [int(h * .9), int(w * .9)])
    return F.interpolate(c, (h, w), mode="bilinear", align_corners=False)
