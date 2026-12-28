"""Build literature.csv, literature_table.md and paper/references.bib from verified records.

Titles, authors and years come from the arXiv / Crossref records saved in arxiv.json and dois.json,
never typed from memory. Hand-written fields are the reading notes. `depth`: full = methods and results were read (through a fetch
tool's account of the full text); abstract = only the abstract or a summary was read, so methods, data or
limits not given there are recorded as "not checked".
"""
import csv, json, re
from pathlib import Path
H = Path(__file__).parent
AX = {p["id"].split("v")[0]: p for p in json.loads((H / "arxiv.json").read_text())}
DO = {k.lower(): v for k, v in json.loads((H / "dois.json").read_text()).items()}
NC = "not checked"
# key: (arxiv, doi, venue, year, peer, threat, method, data, metrics, finding, limits, relevance, code, depth)
P = {
"ruiz2020": ("2003.01279","10.1007/978-3-030-66823-5_14","ECCV Workshops",2020,1,"GAN face editing","PGD perturbations that disrupt conditional image-translation networks, with spread-spectrum evasion of blur defences",NC,NC,"Image-translation deepfake models can be disrupted by small perturbations",NC,"Origin of deepfake disruption",NC,"abstract"),
"huang2022cmua": ("2105.10872","10.1609/aaai.v36i1.19982","AAAI",2022,1,"GAN face editing","One universal perturbation trained across several face-manipulation models",NC,NC,"A single universal watermark can disrupt several deepfake models",NC,"Cross-model ensemble precedent",NC,"abstract"),
"aneja2022tafim": ("2112.09151","10.1007/978-3-031-19781-9_4","ECCV",2022,1,"GAN face editing","Learned generator that produces image-specific protective perturbations towards a set target",NC,NC,"Feed-forward protection against facial manipulation",NC,"Feed-forward alternative to optimisation",NC,"abstract"),
"wang2022antiforgery": ("2206.00477","10.24963/ijcai.2022/107","IJCAI",2022,1,"GAN face editing","Perceptual-aware perturbations placed in Lab colour space",NC,NC,"Reported to resist common image transformations","Background cropping can remove part of the perturbation","Perceptual shaping precedent",NC,"abstract"),
"qu2024dfrap": (None,"10.1109/tifs.2024.3372803","IEEE TIFS",2024,1,"GAN face editing","A GAN (ComGAN) learns to approximate platform compression and is placed inside the optimisation","CelebA sent through real social networks",NC,"Protection can persist through real social-network compression",NC,"Closest prior work on social-media persistence",NC,"abstract"),
"shim2025leat": ("2307.01520","10.1016/j.eswa.2025.127417","Expert Syst. Appl.",2025,1,"GAN and diffusion face editing","Latent-encoder attack summed over models with a normalised gradient ensemble; 30 PGD steps, eps 0.05","500 CelebA-HQ source images","L2, identity loss, LPIPS, disruption success rate","Grey-box average success 87.5% against 84.7% for an image-space attack, about 46x faster on an A100","Slightly weaker than the image attack in the white-box case; no compression test on the page read","Closest prior work on latent ensembles","not stated","full"),
"feng2026cr": (None,"10.1109/tcsvt.2025.3626505","IEEE TCSVT",2026,1,"Deepfake face editing","Compression-resistant perturbation for real-world proactive defence",NC,NC,"Title and record only",NC,"Compression robustness is an active topic",NC,"record"),
"jeong2025faceshield": ("2412.09921","10.1109/iccv51701.2025.00965","ICCV",2025,1,"Diffusion and GAN face swapping","Attacks diffusion attention and face-feature extractors, with blur and low-pass filtering of the noise",NC,NC,"Covers diffusion and GAN deepfakes with better imperceptibility",NC,"Face-specific defence",NC,"abstract"),
"yao2025eolt": ("2512.07228",None,"arXiv",2025,0,"Face swapping","Learns the distribution of training transformations with a policy network instead of uniform EOT",NC,"average robustness over 30 transformations","Robustness depends strongly on the training transformations; 26% higher average robustness reported",NC,"Shows our uniform chain sampling is not optimal",NC,"abstract"),
"baek2026benchmark": ("2611.27253",None,"ICML",2026,1,"GAN and diffusion face editing/swapping","Benchmark of 7 defences (plus 2 ensembles) on 8 generators","CelebA-HQ at 256 px; FFHQ, VGGFace2-HQ in the appendix","MSE, PSNR, SSIM, LPIPS, identity metrics, transfer efficiency","Best white-box scores go with sharp loss under post-processing and poor transfer","No latent text-to-image models and no repeated upload chains on the part read","Benchmark that defines the evaluation axes we use","project page","full"),
"shan2020fawkes": ("2002.08327",None,"USENIX Security",2020,1,"Face recognition training","Feature-space cloaks added to one's own photos before sharing",NC,"protection success rate","95%+ protection against user recognition reported",NC,"Different threat: recognition, not generation",NC,"abstract"),
"cherepanova2021lowkey": ("2101.07922",None,"ICLR",2021,1,"Face recognition","Adversarial filter that models the whole recognition pipeline",NC,"recognition accuracy","Commercial recognition APIs reduced to below 1% accuracy",NC,"Social-media protection for a different threat","web tool","abstract"),
"huang2021unlearnable": ("2101.04898",None,"ICLR",2021,1,"Unauthorised training","Error-minimising noise that makes data useless for training",NC,NC,"Personal data can be made unexploitable for training classifiers",NC,"Different threat: training, not editing",NC,"abstract"),
"salman2023photoguard": ("2302.06588",None,"ICML",2023,1,"Diffusion image editing","Encoder attack towards a grey-image latent, and an end-to-end diffusion attack; l-inf 16/255, 200 PGD steps","60 edits of varied images, Stable Diffusion v1.5","FID, SSIM, PSNR, VIFp, FSIM, CLIP similarity","SSIM to the unprotected edit 0.58 (encoder) and 0.50 (diffusion), against 0.75 for random noise","Robustness to transformations and to future models not shown","Main baseline","github.com/MadryLab/photoguard","full"),
"liang2023advdm": ("2302.04578",None,"ICML",2023,1,"Style and subject mimicry","Maximises the diffusion training loss (AdvDM)",NC,NC,"Adversarial examples can block imitation by diffusion models",NC,"Denoiser-attack family",NC,"abstract"),
"liang2023mist": ("2305.12683",None,"arXiv",2023,0,"Style and subject mimicry","Fuses textural (encoder) and semantic (denoiser) losses",NC,NC,"Combined loss improves transfer across mimicry tasks",NC,"Denoiser-attack family",NC,"abstract"),
"shan2023glaze": ("2302.04222",None,"USENIX Security",2023,1,"Style mimicry","Style cloaks for artworks","User studies with over 1,000 artists","artist ratings, CLIP-based genre shift","Over 92% success in normal conditions, over 85% with adaptive countermeasures, as reported by the authors","Later contradicted by honig2025","Different threat: style mimicry",NC,"abstract"),
"le2023antidb": ("2303.15433","10.1109/iccv51070.2023.00202","ICCV",2023,1,"Personalised generation","Perturbations that break DreamBooth fine-tuning",NC,NC,"Fine-tuned models fail to reproduce the protected subject",NC,"Different threat: fine-tuning","project page","abstract"),
"zhao2024can": ("2312.00084","10.1109/cvpr52733.2024.02303","CVPR",2024,1,"Personalised generation","Tests protections under a practical threat model",NC,NC,"Existing perturbations may not be enough to protect privacy or copyright",NC,"Negative evidence",NC,"abstract"),
"cao2023impress": ("2310.19248",None,"NeurIPS",2023,1,"Editing and mimicry","Evaluates how resilient imperceptible perturbations are",NC,NC,"Protective perturbations can be weakened by purification",NC,"Negative evidence",NC,"abstract"),
"sandoval2023jpeg": ("2304.02234",None,"arXiv",2023,0,"Diffusion image editing","JPEG at qualities 65 to 95 applied to PhotoGuard images before editing","A few example images","visual inspection only","JPEG at quality 85 to 95 was enough to restore edits against the encoder attack","No numbers, no sample size","Direct motivation; we add measurement","not stated","full"),
"honig2025": ("2406.12027",None,"ICLR",2025,1,"Style mimicry","Crowd-worker comparison of mimicry with and without protection","10 artists, 18 images each, Stable Diffusion 2.1","share of comparisons preferring the mimic","With the best single method, 39 to 45% of raters preferred the mimic from protected art (50% = no protection)","One base model and one fine-tuning script","Strongest negative evidence; limits our claims","not checked","full"),
"xue2024sds": ("2311.12832",None,"ICLR",2024,1,"Diffusion mimicry","Score-distillation-based protection focused on the encoder",NC,NC,"The encoder is the weak point of latent diffusion models",NC,"Supports attacking encoders","github.com/xavihart/Diff-Prot","abstract"),
"xue2024pixel": ("2404.13320",None,"arXiv",2024,0,"Latent and pixel diffusion","Attacks on pixel-space diffusion models",NC,NC,"Gradient attacks that work on latent models fail on pixel-space models",NC,"Limits the scope of any encoder attack",NC,"abstract"),
"li2024pid": ("2406.15305",None,"ICML",2024,1,"Diffusion fine-tuning","Prompt-independent attack on the visual encoder",NC,NC,"Encoder-only protection works without knowing the prompt",NC,"Supports attacking encoders",NC,"abstract"),
"zheng2025ace": ("2310.04687",None,"ICLR",2025,1,"Diffusion customisation","Targeted rather than untargeted attack",NC,NC,"Targeted attacks beat untargeted ones for customisation",NC,"Choice of objective",NC,"abstract"),
"wang2024simac": ("2312.07865","10.1109/cvpr52733.2024.01145","CVPR",2024,1,"Personalised generation","Adaptive timestep search and frequency-aware features",NC,NC,"Low timesteps matter most for the perturbation",NC,"Different threat: fine-tuning","github.com/somuchtome/SimAC","abstract"),
"liu2024metacloak": ("2311.13127","10.1109/cvpr52733.2024.02286","CVPR",2024,1,"Personalised generation","Pool of surrogate diffusion models plus transformation sampling","VGGFace2 and CelebA-HQ",NC,"Transferable and transformation-robust protection reported",NC,"Ensemble + EOT precedent","github.com/liuyixin-louis/MetaCloak","abstract"),
"chen2024editshield": ("2311.12066","10.1007/978-3-031-73036-8_8","ECCV",2024,1,"Instruction-guided editing","Maximises latent distance under blur, rotation and crop; l-inf 4/255, up to 30 steps","2,000 IPr2Pr and 1,000 MagicBrush images","CLIP similarities, PSNR, SSIM, GPT-4V and human ratings","Lower similarity of edits than PhotoGuard; removing EOT weakens it","No black-box online editors","Second baseline","not stated","full"),
"lo2024distraction": (None,"10.1109/cvpr52733.2024.02309","CVPR",2024,1,"Diffusion image editing","Memory-efficient attack on cross-attention",NC,NC,"Title and record only",NC,"Compute cost is a known barrier",NC,"record"),
"choi2025diffusionguard": ("2410.05694",None,"ICLR",2025,1,"Diffusion inpainting","Attacks the first denoising step, with mask augmentation","InpaintGuardBench: 42 images, 2,100 tasks",NC,"Stronger than PhotoGuard at about 11 s against 90 s","Closed-source editors and personalisation not covered","Efficiency through a cheaper objective",NC,"abstract"),
"bala2025dctshield": ("2504.17894","10.1109/iccv51701.2025.01754","ICCV",2025,1,"Diffusion editing and inpainting","Optimises quantised DCT coefficients inside the JPEG pipeline, minimising the latent norm; 1,000 steps","150 OmniEdit and 56 portrait samples","LPIPS, FID, PSNR, SSIM, VIFp","JPEG-domain perturbations are designed to survive JPEG 65 to 95","Numbers for JPEG only in a figure","JPEG robustness by construction","not stated","full"),
"wang2025facelock": ("2411.16832","10.1109/cvpr52734.2025.02217","CVPR",2025,1,"Diffusion face editing","Destroys biometric similarity of edited faces (FaceLock)",NC,NC,"Argues for identity-based evaluation of protection",NC,"Motivates our identity metric","github.com/taco-group/FaceLock","abstract"),
"ahn2025fastprotect": ("2412.11423","10.1109/cvpr52734.2025.02682","CVPR",2025,1,"Personalised mimicry","Pre-trained mixture of perturbations chosen by latent clustering","20k training images per domain; four test domains","DISTS, FID","2.9 s on an M1 Max CPU against 370 s for PhotoGuard at 512 px","Some visible distortion; resolution must be matched","CPU cost reference","project page","full"),
"kim2025blurguard": ("2511.00143",None,"NeurIPS",2025,1,"Diffusion editing","Per-region Gaussian blur of the noise, tuned by a power-spectrum loss","80 images per editing task","LPIPS, SSIM, PSNR, FID, CLIP similarity","Keeps 92.9% of FID-based protection after purification, baselines 38.5 to 48.4%","Copies already public stay unprotected; manual editing not stopped","Low-frequency noise survives better","github.com/jsu-kim/BlurGuard","full"),
"ozden2026diffvax": ("2411.17957",None,"ICLR",2026,1,"Diffusion inpainting","Feed-forward UNet++ immuniser trained through an inpainting model","1,000 human images, 2,000 prompts","SSIM, PSNR, FSIM, CLIP-T, runtime, human ranking","0.07 s per image; SSIM of edits 0.519 without and 0.530 with JPEG","Each editing tool needs its own training","Feed-forward speed reference","project page","full"),
"fardin2026metacloakjpeg": ("2604.18537",None,"arXiv",2026,0,"Personalised generation","Differentiable JPEG with straight-through rounding and a quality curriculum; eps 8/255","4 CelebA-HQ images (proof of concept)","denoising loss, JPEG survival rate","91.3% JPEG survival rate at 32.7 dB PSNR","Four images; the loss is only a proxy for protection","Same JPEG idea as ours",NC,"abstract"),
"sun2026transform": ("2604.23688","10.1145/3767308.3836342","ACM MM",2026,1,"Editing and talking-face generation","Tests defences under JPEG 75, 0.5x resize and the two combined","First 100 CelebA-HQ images","SSIM, PSNR, FID, identity, LPIPS, lip-sync","JPEG followed by resizing nearly cancels DF-RAP (SSIM 0.51 to 0.88)","One two-step chain; screenshots not tested","Closest prior evaluation; we add longer chains, screenshots and noise controls","github.com/Richen7418/TIP-RSR","full"),
"nasery2026mirage": ("2606.26199",None,"arXiv",2026,0,"Commercial image editors","Perturbs the image so that the editor's moderation filter refuses it",NC,"refusal rate","Reported robust to JPEG 50 and a simulated screenshot (72% worst case)",NC,"Different mechanism with screenshot tests",NC,"abstract"),
"lee2026universal": ("2602.14679",None,"ECCV",2026,1,"Diffusion editing","One image-agnostic perturbation with a semantic target",NC,NC,"A universal perturbation can immunise images against editing",NC,"Removes per-image optimisation",NC,"abstract"),
"guo2026srim": ("2610.07464",None,"arXiv",2026,0,"Diffusion-transformer editing","Worst-case optimisation over resize scales on the FLUX.2 VAE; eps 4/255, 200 steps","160 Unsplash photos of at least 12 MP","LPIPS, PSNR, SSIM, CLIP-I","Worst-case LPIPS 0.463 against 0.192 for Mist + EOT; falls to 0.150 with JPEG 75","One VAE family per run; 176 s on an L40S GPU","Closest prior work on resizing","github.com/ZhongliangGuo/SRIM","full"),
"lee2026rethinking": ("2612.15036",None,"arXiv",2026,0,"Editing, inpainting, image-to-video","Attacks the earliest VAE block of one surrogate; eps 12/255, 50 steps","ImageNet-Edit, 42 inpainting pairs, 50 VBench images","LPIPS, PSNR, SSIM, CLIP and others","Early features transfer across SD1.4, SD3 and FLUX.1 and keep about 95% after purification","Single surrogate per run; about 6 s on an unstated GPU","Closest prior work on cross-VAE transfer","promised on acceptance","full"),
"pleimling2026": ("2602.22197","10.1109/satml68715.2026.00050","IEEE SaTML",2026,1,"Attacks on protections","Re-uses off-the-shelf image-to-image models as denoisers","8 case studies, 6 protection schemes",NC,"General image models remove many protective perturbations",NC,"Limits our claims against a motivated adversary",NC,"abstract"),
"li2024prime": ("2402.01239",None,"arXiv",2024,0,"Video editing","Protection for video built with efficiency in mind",NC,NC,"Image methods applied frame by frame leave efficiency and effectiveness gaps",NC,"Video extension",NC,"abstract"),
"fernandez2023": ("2303.15435",None,"ICCV",2023,1,"Provenance of generated images","Fine-tunes the latent decoder to embed a watermark",NC,"detection accuracy","Over 90% detection on images cropped to 10% at a false-positive rate below 1e-6",NC,"Provenance, complementary to protection","github.com/facebookresearch/stable_signature","abstract"),
"nguyenle2025survey": (None,"10.1145/3771296","ACM Comput. Surv.",2025,1,"Survey","Survey of disruption and watermarking defences","survey","survey","Organises proactive deepfake defence",NC,"Field overview","n/a","record"),
"zhang2026survey": ("2608.04314",None,"arXiv",2026,0,"Survey","Survey of protective perturbations over the content lifecycle","survey","survey","Connects recognition, training, generation and audit protections",NC,"Field overview","n/a","abstract"),
"umbach2024": ("2402.01721","10.1145/3613904.3642382","CHI",2024,1,"Harm evidence","Survey of over 16,000 respondents in 10 countries","16,000+ respondents","self-report","2.2% of respondents reported victimisation by non-consensual synthetic intimate imagery","Self-report survey","Motivation","n/a","abstract"),
}
TOOLS = {  # cited for methods or tools; not part of the 40+ reviewed defence papers
"rombach2022": ("2112.10752","10.1109/cvpr52688.2022.01042","CVPR",2022), "zhang2018lpips": ("1801.03924","10.1109/cvpr.2018.00068","CVPR",2018),
"wang2004ssim": (None,"10.1109/tip.2003.819861","IEEE Trans. Image Process.",2004), "athalye2018": ("1707.07397",None,"ICML",2018),
"madry2018": ("1706.06083",None,"ICLR",2018), "zhong2021sface": (None,"10.1109/tip.2020.3048632","IEEE Trans. Image Process.",2021),
"chen2020animegan": (None,"10.1007/978-981-15-5577-0_18","ISICA",2020)}
MISC = r"""
@misc{taesd, author={Bohan, Ollin Boer}, title={{TAESD}: Tiny AutoEncoder for {Stable Diffusion}}, howpublished={GitHub repository}, url={https://github.com/madebyollin/taesd}, note={MIT licence. Accessed 27 December 2026}}
@misc{fakerportraits, author={{Faker contributors}}, title={Faker Assets for Person Portraits}, howpublished={GitHub repository}, url={https://github.com/faker-js/assets-person-portrait}, note={AI-generated portraits, CC0 1.0. Accessed 27 December 2026}}
@misc{animegan2, author={{bryandlee}}, title={{PyTorch} implementation of {AnimeGANv2}}, howpublished={GitHub repository}, url={https://github.com/bryandlee/animegan2-pytorch}, note={MIT licence. Accessed 27 December 2026}}
@misc{c2pa, author={{Coalition for Content Provenance and Authenticity}}, title={Content Credentials: {C2PA} Technical Specification, version 2.2}, year={2025}, url={https://c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html}}
"""


def rec(ax, doi):
    a, d = AX.get(ax or ""), DO.get((doi or "").lower())
    if d and d.get("ok"):
        return d["title"], (d.get("author_names") or (a or {}).get("authors")), d
    return a["title"], a["authors"], None


def url(ax, doi):
    return f"https://doi.org/{doi}" if doi else f"https://arxiv.org/abs/{ax}"


def bib(key, ax, doi, venue, year):
    t, au, d = rec(ax, doi)
    t = re.sub(r"\b([A-Z][a-z]*[A-Z]\w*|[A-Z]{2,}\w*|DeepFakes?|Stable Diffusion|AI)\b", r"{\1}", t).replace("&", r"\&")
    f = dict(author=" and ".join(au), title=t, year=year)
    if venue == "arXiv":
        kind, f["journal"] = "article", f"arXiv preprint arXiv:{ax}"
    elif d and d.get("volume") and "Lecture" not in d["journal"] and "Conference" not in d["journal"]:
        kind, f["journal"] = "article", d["journal"].replace("&", r"\&")
        for a, b in (("volume", "volume"), ("number", "issue"), ("pages", "page")):
            if d.get(b): f[a] = str(d[b]).replace("-", "--")
    else:
        kind, f["booktitle"] = "inproceedings", {"IEEE SaTML": "IEEE Conference on Secure and Trustworthy Machine Learning (SaTML)"}.get(venue, venue)
        if d and d.get("page"): f["pages"] = d["page"].replace("-", "--")
    f["url"] = url(ax, doi)
    return f"@{kind}{{{key},\n" + ",\n".join(f"  {k}={{{v}}}" for k, v in f.items()) + "\n}\n"


if __name__ == "__main__":
    cols = ["key","title","authors","year","venue","peer_reviewed","url","threat_model","methodology","dataset","metrics","main_findings","reported_limitations","relevance","source_code","reading_depth"]
    rows, out = [], []
    for k, (ax, doi, venue, year, peer, threat, meth, data, met, find, lim, relv, code, depth) in P.items():
        t, au, _ = rec(ax, doi)
        rows.append([k, t, "; ".join(au), year, venue, "yes" if peer else "preprint", url(ax, doi), threat, meth, data, met, find, lim, relv, code, depth])
        out.append(bib(k, ax, doi, venue, year))
    out += [bib(k, *v) for k, v in TOOLS.items()]
    with (H / "literature.csv").open("w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    md = ["| Paper | Venue | Threat model | Method | Main finding | Limitation | Read |", "|---|---|---|---|---|---|---|"]
    for r in rows:
        first = r[2].split(";")[0].split()[-1]
        md.append(f"| [{first} {r[3]}]({r[6]}) | {r[4]}{'' if r[5]=='yes' else ' (preprint)'} | {r[7]} | {r[8]} | {r[11]} | {r[12]} | {r[15]} |")
    (H / "literature_table.md").write_text("\n".join(md) + "\n")
    (H.parent / "paper/references.bib").write_text("\n".join(out) + MISC)
    print(len(rows), "papers;", sum(r[5] == "yes" for r in rows), "peer reviewed;", sum(r[15] == "full" for r in rows), "read in full")
