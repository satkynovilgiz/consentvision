"""Image quality, latent and identity metrics. Images are (1,3,H,W) tensors in [0,1]."""
import math
from pathlib import Path
import numpy as np
import torch
from skimage.metrics import structural_similarity
from ..models import WEIGHTS

_lpips = None


def psnr(a, b):
    m = float((a - b).pow(2).mean())
    return math.inf if m == 0 else -10 * math.log10(m)


def ssim(a, b):
    f = lambda t: t[0].permute(1, 2, 0).numpy()
    return float(structural_similarity(f(a), f(b), channel_axis=2, data_range=1.0, gaussian_weights=True,
                                       sigma=1.5, use_sample_covariance=False))


def lpips_model():
    global _lpips
    if _lpips is None:
        import lpips
        _lpips = lpips.LPIPS(net="alex", pretrained=False, pnet_rand=True, verbose=False).eval().requires_grad_(False)
        heads = Path(lpips.__file__).parent / "weights/v0.1/alex.pth"   # legacy pickle shipped in the lpips wheel
        _lpips.load_state_dict(torch.load(heads, map_location="cpu", weights_only=False), strict=False)
        sd = torch.load(WEIGHTS / "lpips_alex_backbone.pt", weights_only=True)
        own = _lpips.net.state_dict()
        assert {k.split(".", 1)[1] for k in own} == set(sd)
        _lpips.net.load_state_dict({k: sd[k.split(".", 1)[1]] for k in own})
    return _lpips


@torch.no_grad()
def lpips_distance(a, b):
    return float(lpips_model()(a, b, normalize=True))


def latent_displacement(z, z0):
    """Relative l2 displacement ||z - z0|| / ||z0 - mean(z0)|| of a latent from its clean counterpart."""
    return float((z - z0).norm() / (z0 - z0.mean((2, 3), keepdim=True)).norm())


class FaceID:
    """Cosine similarity of SFace embeddings (OpenCV Zoo) with YuNet alignment from the clean image."""
    def __init__(self):
        import cv2
        self.cv2 = cv2
        self.det = cv2.FaceDetectorYN.create(str(WEIGHTS / "face_detection_yunet_2023mar.onnx"), "", (256, 256), 0.6)
        self.rec = cv2.FaceRecognizerSF.create(str(WEIGHTS / "face_recognition_sface_2021dec.onnx"), "")

    def bgr(self, x):
        return (x[0].clamp(0, 1) * 255).round().byte().permute(1, 2, 0).numpy()[:, :, ::-1].copy()

    def box(self, x):
        im = self.bgr(x)
        self.det.setInputSize(im.shape[1::-1])
        _, f = self.det.detect(im)
        return None if f is None else f[np.argmax(f[:, 2] * f[:, 3])]

    def embed(self, x, box):
        return self.rec.feature(self.rec.alignCrop(self.bgr(x), box)).copy()

    def cos(self, a, b):
        return float(self.rec.match(a, b, self.cv2.FaceRecognizerSF_FR_COSINE))
