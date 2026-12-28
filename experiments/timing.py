"""Wall time of protection on an otherwise idle machine -> results/timing.csv"""
import csv, resource, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import torch
from src.preprocessing import ROOT, load_image, split
from src.protection import Config, Protector
torch.set_num_threads(2)
P, ids, rows = Protector(), [r["id"] for r in split()[1]], []
for c in ("photoguard", "consentvision"): P(load_image(ROOT / f"datasets/portraits/{ids[0]}.jpg", 256), Config(c, steps=4))  # warm-up
for size, n, conds in ((256, 5, ("photoguard", "editshield", "consentvision")), (512, 2, ("consentvision",)), (1024, 1, ("consentvision",))):
    for i in ids[:n]:
        x = load_image(ROOT / f"datasets/portraits/{i}.jpg", size)
        for c in conds:
            _, info = P(x, Config(c)); rows.append((c, size, i, round(info["seconds"], 2))); print(rows[-1], flush=True)
    print("peak RSS MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
with (ROOT / "results/timing.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["condition", "size", "image", "seconds"]); w.writerows(rows)
