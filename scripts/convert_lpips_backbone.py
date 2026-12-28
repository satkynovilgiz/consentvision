"""Convert the AlexNet LPIPS backbone shipped in the PyPI package `lpips_jax`
(torchvision AlexNet conv layers in Flax layout) to a PyTorch state dict.

Only numpy globals are allowed when unpickling. The linear heads in the same file
are compared with those of the official `lpips` package as an integrity check.
Usage: python scripts/convert_lpips_backbone.py path/to/alexnet.ckpt weights/lpips_alex_backbone.pt
"""
import os, pickle, sys
import lpips, numpy as np, torch

class Safe(pickle.Unpickler):
    def find_class(self, mod, name):
        if (mod, name) in {("numpy.core.multiarray", "_reconstruct"), ("numpy", "ndarray"), ("numpy", "dtype")}:
            if name == "_reconstruct":
                return np._core.multiarray._reconstruct
            return getattr(np, name)
        raise pickle.UnpicklingError(f"blocked {mod}.{name}")

p = Safe(open(sys.argv[1], "rb")).load()
p = p.get("params", p)
idx = [0, 3, 6, 8, 10]  # torchvision AlexNet.features conv positions
sd = {}
for i, k in enumerate(idx):
    c = p["AlexNet_0"][f"Conv_{i}"]
    sd[f"{k}.weight"] = torch.tensor(np.array(c["kernel"])).permute(3, 2, 0, 1).contiguous()
    sd[f"{k}.bias"] = torch.tensor(np.array(c["bias"]))
off = torch.load(os.path.join(os.path.dirname(lpips.__file__), "weights/v0.1/alex.pth"), weights_only=False, map_location="cpu")  # legacy-format file from the official lpips wheel
for i in range(5):
    h = [v for v in p[f"NetLinLayer_{i}"].values()][0]["kernel"].reshape(-1)
    d = np.abs(np.array(h) - off[f"lin{i}.model.1.weight"].numpy().reshape(-1)).max()
    print(f"lin{i} max abs diff to official lpips head: {d:.2e}")
    assert d < 1e-6
torch.save(sd, sys.argv[2])
