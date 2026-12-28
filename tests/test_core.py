import sys
from pathlib import Path
import pytest, torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.preprocessing import quantize, split, load_image, ROOT
from src.preprocessing.channels import CHANNELS, apply_channel, diff_jpeg, sample_training_chain
from src.metrics import psnr, ssim, lpips_distance, latent_displacement
from src.protection import Config, Protector, perceptual_mask

torch.set_num_threads(2)
WEIGHTS = (ROOT / "weights/taesd_encoder.pth").exists()
needs_weights = pytest.mark.skipif(not WEIGHTS, reason="run scripts/download_assets.sh first")


@pytest.fixture(scope="module")
def x():
    g = torch.Generator().manual_seed(0)
    return torch.nn.functional.interpolate(torch.rand(1, 3, 8, 8, generator=g), (64, 64), mode="bicubic").clamp(0, 1)


def test_metrics_identity_and_known_value(x):
    assert psnr(x, x) == float("inf")
    assert ssim(x, x) == pytest.approx(1)
    assert psnr(torch.zeros(1, 3, 8, 8), torch.full((1, 3, 8, 8), 0.1)) == pytest.approx(20, abs=1e-4)
    z = torch.randn(1, 4, 8, 8)
    assert latent_displacement(z, z) == 0


@pytest.mark.parametrize("name", list(CHANNELS))
def test_channels_keep_shape_and_range(x, name):
    y = apply_channel(quantize(x), name)
    assert y.shape == x.shape and 0 <= y.min() and y.max() <= 1


@pytest.mark.parametrize("q", [50, 75, 90])
def test_differentiable_jpeg_matches_codec_and_has_gradient(x, q):
    import io
    from PIL import Image
    from src.preprocessing import to_pil, to_tensor
    b = io.BytesIO(); to_pil(x).save(b, "JPEG", quality=q); b.seek(0)
    real = to_tensor(Image.open(b).convert("RGB"))
    v = x.clone().requires_grad_()
    y = diff_jpeg(v, q)
    assert psnr(y.detach(), real) > 35
    y.sum().backward()
    assert v.grad.abs().sum() > 0


def test_training_chain_is_seeded(x):
    a, b = (sample_training_chain(x, torch.Generator().manual_seed(3)) for _ in range(2))
    assert torch.equal(a, b)


def test_mask_range(x):
    m = perceptual_mask(x, 0.5)
    assert 0.5 - 1e-6 <= m.min() and m.max() <= 1 + 1e-6


@needs_weights
@pytest.mark.parametrize("method", ["noise", "photoguard", "editshield", "consentvision"])
def test_budget_and_determinism(x, method):
    p, c = Protector(), Config(method, eps=8 / 255, steps=4, seed=1)
    x = quantize(x)
    a, _ = p(x, c)
    b, _ = p(x, c)
    assert torch.equal(a, b)
    assert float((a - x).abs().max() * 255) <= 8 + 1e-3
    assert torch.allclose(a * 255, (a * 255).round(), atol=1e-4)


@needs_weights
def test_protection_beats_noise_in_latent_space(x):
    p, x = Protector(), quantize(x)
    e = p.encoder("sd1")
    z = e(x)
    d = {m: latent_displacement(e(p(x, Config(m, steps=20))[0]), z) for m in ("noise", "consentvision")}
    assert d["consentvision"] > d["noise"]


@pytest.mark.skipif(not (ROOT / "datasets/portraits").exists(), reason="portraits not downloaded")
def test_split_is_disjoint_and_adult():
    dev, ev = split()
    assert not {r["id"] for r in dev} & {r["id"] for r in ev}
    assert min(r["age"] for r in dev + ev) >= 25


def test_paired_statistics():
    import numpy as np
    from src.evaluation.stats import boot_ci, holm, paired
    r = paired(np.arange(1, 21) + 0.5, np.arange(20))
    assert r["diff"] == pytest.approx(1.5) and r["rank_biserial"] == 1 and r["p"] < 1e-3
    assert list(holm([0.01, 0.04, 0.03])) == pytest.approx([0.03, 0.06, 0.06])
    lo, hi = boot_ci([1, 2, 3, 4, 5]); assert lo < 3 < hi
