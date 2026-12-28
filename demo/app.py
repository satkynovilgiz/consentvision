"""ConsentVision local demo.  python demo/app.py  ->  http://127.0.0.1:7860

Everything runs on this computer: no upload, no telemetry, nothing is written to disk except the
PNG you choose to download (Gradio keeps it in a temporary folder until the app closes).
"""
import os, sys, tempfile, warnings
from pathlib import Path
os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")
import gradio as gr
import torch
from PIL import Image, ImageOps
from src.metrics import latent_displacement, lpips_distance, psnr, ssim
from src.models import LABELS, SPACES, load_decoder
from src.preprocessing import to_pil, to_tensor
from src.preprocessing.channels import CHANNEL_LABELS, apply_channel
from src.protection import Config, Protector

P = Protector()
DEC = {}
NOTE = ("**Research prototype, not a safety guarantee.** The change is a small, sometimes visible texture. It can "
        "weaken after re-sharing, may not affect a given AI editor, and can be removed by someone determined. "
        "It cannot protect copies that are already public.")


def protect(im, strength, steps, side, channel, progress=gr.Progress()):
    if im is None:
        raise gr.Error("Choose a photo first.")
    im = ImageOps.exif_transpose(im).convert("RGB")
    s = min(1, side / max(im.size))
    w, h = (max(64, round(v * s / 8) * 8) for v in im.size)
    x = to_tensor(im.resize((w, h), Image.LANCZOS))
    y, info = P(x, Config("consentvision", eps=strength / 255, steps=int(steps), **DEFAULTS),
                lambda i, n: progress(i / n, desc="Protecting"))
    diff = to_pil(((y - x) * 255 / strength * 0.5 + 0.5).clamp(0, 1))
    if "sd1" not in DEC:
        DEC["sd1"] = load_decoder("sd1")
    with torch.no_grad():
        a, b = apply_channel(x, channel), apply_channel(y, channel)
        rows = [[LABELS[k], round(latent_displacement(P.encoder(k)(b), P.encoder(k)(a)), 2)] for k in SPACES]
        seen = [to_pil(DEC["sd1"](P.encoder("sd1")(t)).clamp(0, 1)) for t in (a, b)]
    quality = [["PSNR (dB, higher = closer)", round(psnr(x, y), 1)], ["SSIM (1 = identical)", round(ssim(x, y), 3)],
               ["LPIPS (0 = identical)", round(lpips_distance(x, y), 3)], ["Time (s)", round(info["seconds"], 1)]]
    f = os.path.join(tempfile.mkdtemp(), "protected.png")
    to_pil(y).save(f)
    return (to_pil(x), to_pil(y)), diff, quality, rows, seen[0], seen[1], f


DEFAULTS = dict(mask=True, mask_floor=0.5, smooth=1.0)   # frozen after the pilot, see docs/protocol.md

with gr.Blocks(title="ConsentVision") as app:
    gr.Markdown("# ConsentVision\nProtect a photo on your own computer before you share it.\n\n" + NOTE)
    with gr.Row():
        with gr.Column(scale=1):
            im = gr.Image(type="pil", label="Your photo", sources=["upload", "clipboard"])
            eps = gr.Slider(2, 16, 8, step=1, label="Strength (maximum change per pixel, out of 255)")
            steps = gr.Slider(10, 100, 40, step=10, label="Optimization steps (more = slower, stronger)")
            side = gr.Slider(256, 1024, 512, step=128, label="Longest side of the output (px)")
            ch = gr.Dropdown([(v, k) for k, v in CHANNEL_LABELS.items()], value="none", label="Simulate sharing first")
            go = gr.Button("Protect photo", variant="primary")
        with gr.Column(scale=2):
            out = gr.ImageSlider(label="Original / protected")
            f = gr.File(label="Download protected PNG")
            with gr.Row():
                q = gr.Dataframe(headers=["Image quality", "Value"], label="How visible is the change?")
                d = gr.Dataframe(headers=["Latent space", "Displacement"], label="How far does the AI encoding move?")
            with gr.Row():
                r0 = gr.Image(label="What an SD 1.x autoencoder sees: original")
                r1 = gr.Image(label="What it sees: protected")
                df = gr.Image(label="Change, amplified")
    go.click(protect, [im, eps, steps, side, ch], [out, df, q, d, r0, r1, f])

if __name__ == "__main__":
    app.launch(server_name="127.0.0.1", server_port=int(os.environ.get("PORT", 7860)),
               theme=gr.themes.Default(primary_hue="blue"))
