"""Loaders for the public models used as surrogates, targets and metrics (all run on CPU).

Latent spaces: TAESD distilled autoencoders for SD1.x, SDXL, SD3 and FLUX.1 (MIT, O. B. Bohan).
Image-to-image GAN: AnimeGANv2 face-paint generator (MIT, bryandlee), a benign stylisation edit.
"""
from pathlib import Path
import torch
from .taesd import Encoder, Decoder
from .animegan import Generator

WEIGHTS = Path(__file__).resolve().parents[2] / "weights"
SPACES = {"sd1": ("taesd", 4), "sdxl": ("taesdxl", 4), "sd3": ("taesd3", 16), "flux1": ("taef1", 16)}
LABELS = {"sd1": "SD 1.x", "sdxl": "SDXL", "sd3": "SD3", "flux1": "FLUX.1"}


def _prep(m, sd):
    m.load_state_dict(sd)
    return m.eval().requires_grad_(False).to(memory_format=torch.channels_last)


def load_encoder(name):
    f, c = SPACES[name]
    return _prep(Encoder(c), torch.load(WEIGHTS / f"{f}_encoder.pth", weights_only=True))


def load_decoder(name):
    f, c = SPACES[name]
    return _prep(Decoder(c), torch.load(WEIGHTS / f"{f}_decoder.pth", weights_only=True))


def load_stylizer(name="face_paint_512_v2"):
    g = _prep(Generator(), torch.load(WEIGHTS / f"{name}.pt", weights_only=True))
    return lambda x: g(x * 2 - 1).clamp(-1, 1) * 0.5 + 0.5
