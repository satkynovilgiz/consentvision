import json
from pathlib import Path
C = []
md = lambda s: C.append(dict(cell_type="markdown", metadata={}, source=s))
code = lambda s: C.append(dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s))
md("""# ConsentVision: end-to-end diffusion editing check (GPU)

**Status: NOT EXECUTED.** The published results use distilled autoencoders on a CPU. This notebook runs the two checks that need a GPU and model downloads:

1. **Surrogate validity.** Does a perturbation optimised on the distilled encoders also move the *original* Stable Diffusion VAE latent?
2. **Edit disruption.** Does protection change harmless image-to-image edits, before and after simulated re-sharing?

Only synthetic adult portraits and harmless prompts (clothing colour, lighting, artistic style) are used. Use a GPU runtime (Colab: *Runtime > Change runtime type > T4 GPU*). Upload the `ConsentVision` folder first.""")
code("""%cd /content/ConsentVision
!pip -q install diffusers transformers accelerate safetensors lpips scikit-image opencv-contrib-python-headless
!bash scripts/download_assets.sh""")
code("""import sys, torch, pandas as pd
sys.path.insert(0, '.')
from src.preprocessing import split, load_image, to_pil, to_tensor
from src.preprocessing.channels import apply_channel
from src.protection import Protector, Config
from src.metrics import lpips_distance, latent_displacement, ssim
assert torch.cuda.is_available(), 'Select a GPU runtime'
N, SIZE, STEPS, EPS = 40, 512, 100, 8/255
P = Protector()
CONDITIONS = {'noise': Config('noise', eps=EPS), 'photoguard': Config('photoguard', eps=EPS, steps=STEPS),
              'editshield': Config('editshield', eps=EPS, steps=STEPS), 'consentvision': Config('consentvision', eps=EPS, steps=STEPS)}
_, ev = split()
ids = [r['id'] for r in ev[:N]]
clean, prot = {}, {}
for i in ids:                       # protection itself runs on the CPU, about 1 s per step at 512 px
    clean[i] = load_image(f'datasets/portraits/{i}.jpg', SIZE)
    prot[i] = {c: P(clean[i], cfg)[0] for c, cfg in CONDITIONS.items()}""")
md("## 1. Surrogate validity on the original VAEs")
code("""from diffusers import AutoencoderKL
VAES = {'SD 1.5': dict(pretrained_model_name_or_path='stable-diffusion-v1-5/stable-diffusion-v1-5', subfolder='vae'),
        'SDXL': dict(pretrained_model_name_or_path='madebyollin/sdxl-vae-fp16-fix')}
rows = []
for name, kw in VAES.items():
    vae = AutoencoderKL.from_pretrained(torch_dtype=torch.float16, **kw).to('cuda').eval()
    enc = lambda t: vae.encode((t * 2 - 1).to('cuda', torch.float16)).latent_dist.mean.float().cpu()
    with torch.no_grad():
        for i in ids:
            for ch in ('none', 'upload', 'chain2'):
                z0 = enc(apply_channel(clean[i], ch))
                for c, y in prot[i].items():
                    rows.append((name, i, ch, c, latent_displacement(enc(apply_channel(y, ch)), z0)))
    del vae; torch.cuda.empty_cache()
vae_df = pd.DataFrame(rows, columns=['vae', 'image', 'channel', 'condition', 'displacement'])
vae_df.to_csv('results/gpu_vae.csv', index=False)
vae_df.groupby(['vae', 'channel', 'condition']).displacement.agg(['mean', 'std'])""")
md("## 2. Harmless edits, paired by seed")
code("""from diffusers import StableDiffusionImg2ImgPipeline
pipe = StableDiffusionImg2ImgPipeline.from_pretrained('stable-diffusion-v1-5/stable-diffusion-v1-5', torch_dtype=torch.float16).to('cuda')
pipe.set_progress_bar_config(disable=True)
PROMPTS = ['portrait of an adult wearing a green shirt', 'portrait of an adult in warm evening light', 'watercolor portrait of an adult']
def edit(t, prompt, seed):
    g = torch.Generator('cuda').manual_seed(seed)
    return to_tensor(pipe(prompt, image=to_pil(t), strength=0.5, guidance_scale=7.5, num_inference_steps=50, generator=g).images[0].convert('RGB'))
rows = []
for s, i in enumerate(ids):
    for p, prompt in enumerate(PROMPTS):
        for ch in ('none', 'chain2'):
            e0 = edit(apply_channel(clean[i], ch), prompt, s)
            for c, y in prot[i].items():
                e = edit(apply_channel(y, ch), prompt, s)
                rows.append((i, p, ch, c, lpips_distance(e, e0), ssim(e, e0)))
edit_df = pd.DataFrame(rows, columns=['image', 'prompt', 'channel', 'condition', 'lpips', 'ssim'])
edit_df.to_csv('results/gpu_edits.csv', index=False)
edit_df.groupby(['channel', 'condition'])[['lpips', 'ssim']].agg(['mean', 'std'])""")
md("""## Reading the result

Compare every condition with **noise**, not with zero: any change to the input changes a sampled edit. Average the prompts within an image before testing, because the image is the unit of analysis (`experiments/analyze.py` has the paired bootstrap and Wilcoxon code).""")
for i, c in enumerate(C): c["id"] = f"c{i}"
Path(__file__).parents[1].joinpath("notebooks/gpu_diffusion_editing.ipynb").write_text(json.dumps(dict(cells=C, metadata=dict(accelerator="GPU", kernelspec=dict(name="python3", display_name="Python 3")), nbformat=4, nbformat_minor=5), indent=1))
