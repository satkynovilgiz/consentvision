# Protecting personal photos from AI editing: literature review and research gap

*Ilgiz Satkynov, Independent Computer Vision Researcher | Apart Research Community Member. AI Safety & Digital Privacy. Part of "ConsentVision: Robust Image Protection Against Non-Consensual Deepfakes in Social Media". 27 December 2026.*

Small changes to a photo can disrupt an AI editor that has a similar image encoder, but the published evidence says that this protection fades when the photo is compressed or resized, transfers unevenly to other models, and can be removed on purpose. Compression-robust training, model ensembles and fast feed-forward protection have all been proposed already. What remains thinly measured is how these properties combine: several re-sharing steps in a row, several latent spaces, equal budgets, and a noise control. That is the gap this project addresses.

The need is documented. In a survey of over 16,000 people in ten countries, 2.2% reported being a victim of non-consensual synthetic intimate imagery [Umbach et al. 2024](https://doi.org/10.1145/3613904.3642382) (not read in full).

## What each family of defenses is for

### Five threat models

Defenses that look alike often answer different threats, so results from one do not carry over to another.

- **Editing immunization** aims to spoil a single AI edit of a protected photo. PhotoGuard set the pattern: push the image's latent code towards that of a gray image, or attack the whole diffusion process [Salman et al. 2023](https://arxiv.org/abs/2302.06588). EditShield, DCT-Shield, BlurGuard and SRIM follow it [Chen et al. 2024](https://doi.org/10.1007/978-3-031-73036-8_8); [Bala et al. 2025](https://doi.org/10.1109/iccv51701.2025.01754); [Kim et al. 2025](https://arxiv.org/abs/2511.00143); [Guo et al. 2026](https://arxiv.org/abs/2610.07464). This project belongs here.
- **Anti-personalization** aims to spoil fine-tuning on several photos of one person [Le et al. 2023](https://doi.org/10.1109/iccv51070.2023.00202) (not read in full); [Liu et al. 2024](https://doi.org/10.1109/cvpr52733.2024.02286) (not read in full); [Wang et al. 2024](https://doi.org/10.1109/cvpr52733.2024.01145) (not read in full).
- **Style cloaking** aims to stop imitation of an artist [Shan et al. 2023](https://arxiv.org/abs/2302.04222) (not read in full); [Liang and Wu 2023](https://arxiv.org/abs/2305.12683) (not read in full).
- **Recognition cloaking and unlearnable data** aim to stop face matching or model training, not generation [Shan et al. 2020](https://arxiv.org/abs/2002.08327) (not read in full); [Cherepanova et al. 2021](https://arxiv.org/abs/2101.07922) (not read in full); [Huang et al. 2021](https://arxiv.org/abs/2101.04898) (not read in full).
- **Provenance** records or marks where an image came from [Fernandez et al. 2023](https://arxiv.org/abs/2303.15435) (not read in full). The [C2PA specification](https://c2pa.org/specifications/specifications/2.2/specs/C2PA_Specification.html) does the same with signed metadata. Provenance helps people check an image; it does not stop an edit.

### From GAN face editing to diffusion

Work on GAN face manipulation came first and already tried cross-model universal noise, learned generators and perceptual shaping [Ruiz et al. 2020](https://doi.org/10.1007/978-3-030-66823-5_14) (not read in full); [Huang et al. 2022](https://doi.org/10.1609/aaai.v36i1.19982) (not read in full); [Aneja et al. 2022](https://doi.org/10.1007/978-3-031-19781-9_4) (not read in full); [Wang et al. 2022](https://doi.org/10.24963/ijcai.2022/107) (not read in full). Latent diffusion moved attention to the image encoder, which several groups identify as the weak point [Xue et al. 2024](https://arxiv.org/abs/2311.12832) (not read in full); [Li et al. 2024](https://arxiv.org/abs/2406.15305) (not read in full). The same property limits the approach: attacks that work on latent models were reported to fail on pixel-space diffusion models [Xue and Chen 2024](https://arxiv.org/abs/2404.13320) (not read in full).

## What the evidence says

### Protection fades with ordinary processing

The effect of compression is well supported, although the first report was qualitative. JPEG at quality 85 to 95 was enough to restore edits of images protected by PhotoGuard's encoder attack, judged by eye on a few examples [Sandoval-Segura et al. 2023](https://arxiv.org/abs/2304.02234). A 2026 evaluation on 100 faces put numbers on it: after JPEG and a half-size resize, edits of images protected by DF-RAP returned from SSIM 0.51 to 0.88 against the unprotected edit [Sun et al. 2026](https://doi.org/10.1145/3767308.3836342). Resizing alone is as serious. For 12-megapixel photos, the best earlier method kept a worst-case LPIPS of 0.19 and SRIM reached 0.46, which JPEG at quality 75 cut to 0.15 [Guo et al. 2026](https://arxiv.org/abs/2610.07464).

### Robust training helps, and is not new

Modeling the channel during optimization is an established remedy. DF-RAP learned an approximation of social-network compression [Qu et al. 2024](https://doi.org/10.1109/tifs.2024.3372803) (not read in full). DCT-Shield optimizes inside the JPEG pipeline [Bala et al. 2025](https://doi.org/10.1109/iccv51701.2025.01754), and MetaCloak-JPEG uses a differentiable JPEG layer, tested on four images [Fardin et al. 2026](https://arxiv.org/abs/2604.18537) (not read in full). Two findings warn against a naive version. Robustness depends strongly on which transformations are sampled, and uniform sampling is not the best choice [Yao et al. 2025](https://arxiv.org/abs/2512.07228) (not read in full). Low-frequency noise also survives better than fine noise: BlurGuard kept 93% of its effect after purification against 38 to 48% for its baselines [Kim et al. 2025](https://arxiv.org/abs/2511.00143).

### Transfer between models is partial

Averaging normalized gradients over several latent encoders improved average disruption on models with a known encoder but unknown target, from 84.7% to 87.5% [Shim and Yoon 2025](https://doi.org/10.1016/j.eswa.2025.127417). A 2026 benchmark found that single-source defenses transfer poorly and that the strongest white-box scores go with the sharpest losses elsewhere [Baek et al. 2026](https://arxiv.org/abs/2611.27253). The most recent work reports that features from the first encoder block transfer across SD 1.4, SD3 and FLUX.1 [Lee et al. 2026](https://arxiv.org/abs/2612.15036).

### Cost has dropped where training is allowed

Per-image optimization is slow without a GPU: 370 s on a laptop-class CPU for PhotoGuard at 512 px, by one group's measurement. Pre-computed noise took 2.9 s [Ahn et al. 2025](https://doi.org/10.1109/cvpr52734.2025.02682), and a trained immunizer 0.07 s on a GPU [Ozden et al. 2026](https://arxiv.org/abs/2411.17957). Both need training data and a GPU beforehand, and the immunizer must be retrained for each editor.

### Determined removal remains unsolved

No current perturbation should be presented as reliable against a motivated adversary. In a crowd-worker study, simple preparation brought imitation of protected art to near parity with unprotected art [Hönig et al. 2025](https://arxiv.org/abs/2406.12027). Other groups reached similar conclusions with purification and with ordinary image models [Cao et al. 2023](https://arxiv.org/abs/2310.19248) (not read in full); [Zhao et al. 2024](https://doi.org/10.1109/cvpr52733.2024.02303) (not read in full); [Pleimling et al. 2026](https://doi.org/10.1109/satml68715.2026.00050) (not read in full).

## Research gaps

| Candidate direction | Status in the literature | Verdict |
|---|---|---|
| Persistence after compression | Several methods and evaluations | Not novel as a method |
| Persistence after screenshots and repeated sharing | One two-step chain; one simulated screenshot for a different mechanism | **Thin** |
| Cross-model generalization | Ensembles and early-layer attacks exist | Not novel as a method |
| Persistence and generalization measured together | Partial in 2026 work, without repeated sharing | **Thin** |
| Matched noise control | Used by PhotoGuard and LEAT; not seen carried through re-sharing tests in the papers read | **Thin** |
| CPU cost without prior training | Pre-computed noise needs GPU training | **Open** |
| Fairness across appearance | No results seen in the papers read | Open; needs better data |
| Video | Several dedicated methods | Out of scope here |

## Three possible contributions

**1. A paired audit of persistence across a re-sharing chain and four latent spaces.** *Motivation:* the copy that reaches an editor has usually been processed more than once. *Related work:* [Sun et al. 2026](https://doi.org/10.1145/3767308.3836342); [Baek et al. 2026](https://arxiv.org/abs/2611.27253). *Gap:* longer chains, screenshots, matched noise and several text-to-image latent spaces in one design. *Improvement:* score protected against unprotected images after the same channel, so channel damage does not count as protection. *Feasibility:* high; a CPU suffices with distilled encoders. *Challenge:* encoder-level scores are a proxy for real edits. *Evaluation:* pre-specified paired tests.

**2. A CPU-scale protector that samples one latent space and one re-sharing chain per step.** *Motivation:* most people have no GPU. *Related work:* [Shim and Yoon 2025](https://doi.org/10.1016/j.eswa.2025.127417); [Qu et al. 2024](https://doi.org/10.1109/tifs.2024.3372803) (not read in full); [Liu et al. 2024](https://doi.org/10.1109/cvpr52733.2024.02286) (not read in full). *Gap:* the ingredients exist, but usually with full-size models. *Improvement:* distilled autoencoders and sampling keep the cost of a single-encoder attack. *Feasibility:* high. *Challenge:* sampling splits a fixed budget between spaces, so the attack on any one space is weaker. *Evaluation:* ablation, leave-one-space-out, equal steps and budget.

**3. Protection that is fair across skin tone, age and gender presentation.** *Motivation:* protection that varies by appearance would repeat known harms. *Gap:* rarely reported. *Feasibility:* low at present, because it needs consented and balanced real portraits and an agreed skin-tone annotation. *Evaluation:* group-wise effect sizes with equivalence tests.

**Selected:** contribution 1 as the scientific claim, with contribution 2 as the instrument that makes it possible on a laptop. No claim of a new class of method is made. Contribution 3 is on the roadmap.

## Appendix: papers reviewed

"full" means the methods and results were read; "abstract" and "record" mean that only that was read. All fields, including datasets, metrics and code, are in `literature.csv`.

| Paper | Venue | Threat model | Method | Main finding | Limitation | Read |
|---|---|---|---|---|---|---|
| [Ruiz 2020](https://doi.org/10.1007/978-3-030-66823-5_14) | ECCV Workshops | GAN face editing | PGD perturbations that disrupt conditional image-translation networks, with spread-spectrum evasion of blur defenses | Image-translation deepfake models can be disrupted by small perturbations | not checked | abstract |
| [Huang 2022](https://doi.org/10.1609/aaai.v36i1.19982) | AAAI | GAN face editing | One universal perturbation trained across several face-manipulation models | A single universal watermark can disrupt several deepfake models | not checked | abstract |
| [Aneja 2022](https://doi.org/10.1007/978-3-031-19781-9_4) | ECCV | GAN face editing | Learned generator that produces image-specific protective perturbations towards a set target | Feed-forward protection against facial manipulation | not checked | abstract |
| [Wang 2022](https://doi.org/10.24963/ijcai.2022/107) | IJCAI | GAN face editing | Perceptual-aware perturbations placed in Lab color space | Reported to resist common image transformations | Background cropping can remove part of the perturbation | abstract |
| [Qu 2024](https://doi.org/10.1109/tifs.2024.3372803) | IEEE TIFS | GAN face editing | A GAN (ComGAN) learns to approximate platform compression and is placed inside the optimization | Protection can persist through real social-network compression | not checked | abstract |
| [Shim 2025](https://doi.org/10.1016/j.eswa.2025.127417) | Expert Syst. Appl. | GAN and diffusion face editing | Latent-encoder attack summed over models with a normalized gradient ensemble; 30 PGD steps, eps 0.05 | Gray-box average success 87.5% against 84.7% for an image-space attack, about 46x faster on an A100 | Slightly weaker than the image attack in the white-box case; no compression test on the page read | full |
| [Feng 2026](https://doi.org/10.1109/tcsvt.2025.3626505) | IEEE TCSVT | Deepfake face editing | Compression-resistant perturbation for real-world proactive defense | Title and record only | not checked | record |
| [Jeong 2025](https://doi.org/10.1109/iccv51701.2025.00965) | ICCV | Diffusion and GAN face swapping | Attacks diffusion attention and face-feature extractors, with blur and low-pass filtering of the noise | Covers diffusion and GAN deepfakes with better imperceptibility | not checked | abstract |
| [Yao 2025](https://arxiv.org/abs/2512.07228) | arXiv (preprint) | Face swapping | Learns the distribution of training transformations with a policy network instead of uniform EOT | Robustness depends strongly on the training transformations; 26% higher average robustness reported | not checked | abstract |
| [Baek 2026](https://arxiv.org/abs/2611.27253) | ICML | GAN and diffusion face editing/swapping | Benchmark of 7 defenses (plus 2 ensembles) on 8 generators | Best white-box scores go with sharp loss under post-processing and poor transfer | No latent text-to-image models and no repeated upload chains on the part read | full |
| [Shan 2020](https://arxiv.org/abs/2002.08327) | USENIX Security | Face recognition training | Feature-space cloaks added to one's own photos before sharing | 95%+ protection against user recognition reported | not checked | abstract |
| [Cherepanova 2021](https://arxiv.org/abs/2101.07922) | ICLR | Face recognition | Adversarial filter that models the whole recognition pipeline | Commercial recognition APIs reduced to below 1% accuracy | not checked | abstract |
| [Huang 2021](https://arxiv.org/abs/2101.04898) | ICLR | Unauthorized training | Error-minimizing noise that makes data useless for training | Personal data can be made unexploitable for training classifiers | not checked | abstract |
| [Salman 2023](https://arxiv.org/abs/2302.06588) | ICML | Diffusion image editing | Encoder attack towards a gray-image latent, and an end-to-end diffusion attack; l-inf 16/255, 200 PGD steps | SSIM to the unprotected edit 0.58 (encoder) and 0.50 (diffusion), against 0.75 for random noise | Robustness to transformations and to future models not shown | full |
| [Liang 2023](https://arxiv.org/abs/2302.04578) | ICML | Style and subject mimicry | Maximizes the diffusion training loss (AdvDM) | Adversarial examples can block imitation by diffusion models | not checked | abstract |
| [Liang 2023](https://arxiv.org/abs/2305.12683) | arXiv (preprint) | Style and subject mimicry | Fuses textural (encoder) and semantic (denoiser) losses | Combined loss improves transfer across mimicry tasks | not checked | abstract |
| [Shan 2023](https://arxiv.org/abs/2302.04222) | USENIX Security | Style mimicry | Style cloaks for artworks | Over 92% success in normal conditions, over 85% with adaptive countermeasures, as reported by the authors | Later contradicted by honig2025 | abstract |
| [Le 2023](https://doi.org/10.1109/iccv51070.2023.00202) | ICCV | Personalized generation | Perturbations that break DreamBooth fine-tuning | Fine-tuned models fail to reproduce the protected subject | not checked | abstract |
| [Zhao 2024](https://doi.org/10.1109/cvpr52733.2024.02303) | CVPR | Personalized generation | Tests protections under a practical threat model | Existing perturbations may not be enough to protect privacy or copyright | not checked | abstract |
| [Cao 2023](https://arxiv.org/abs/2310.19248) | NeurIPS | Editing and mimicry | Evaluates how resilient imperceptible perturbations are | Protective perturbations can be weakened by purification | not checked | abstract |
| [Sandoval-Segura 2023](https://arxiv.org/abs/2304.02234) | arXiv (preprint) | Diffusion image editing | JPEG at qualities 65 to 95 applied to PhotoGuard images before editing | JPEG at quality 85 to 95 was enough to restore edits against the encoder attack | No numbers, no sample size | full |
| [Hönig 2025](https://arxiv.org/abs/2406.12027) | ICLR | Style mimicry | Crowd-worker comparison of mimicry with and without protection | With the best single method, 39 to 45% of raters preferred the mimic from protected art (50% = no protection) | One base model and one fine-tuning script | full |
| [Xue 2024](https://arxiv.org/abs/2311.12832) | ICLR | Diffusion mimicry | Score-distillation-based protection focused on the encoder | The encoder is the weak point of latent diffusion models | not checked | abstract |
| [Xue 2024](https://arxiv.org/abs/2404.13320) | arXiv (preprint) | Latent and pixel diffusion | Attacks on pixel-space diffusion models | Gradient attacks that work on latent models fail on pixel-space models | not checked | abstract |
| [Li 2024](https://arxiv.org/abs/2406.15305) | ICML | Diffusion fine-tuning | Prompt-independent attack on the visual encoder | Encoder-only protection works without knowing the prompt | not checked | abstract |
| [Zheng 2025](https://arxiv.org/abs/2310.04687) | ICLR | Diffusion customization | Targeted rather than untargeted attack | Targeted attacks beat untargeted ones for customization | not checked | abstract |
| [Wang 2024](https://doi.org/10.1109/cvpr52733.2024.01145) | CVPR | Personalized generation | Adaptive timestep search and frequency-aware features | Low timesteps matter most for the perturbation | not checked | abstract |
| [Liu 2024](https://doi.org/10.1109/cvpr52733.2024.02286) | CVPR | Personalized generation | Pool of surrogate diffusion models plus transformation sampling | Transferable and transformation-robust protection reported | not checked | abstract |
| [Chen 2024](https://doi.org/10.1007/978-3-031-73036-8_8) | ECCV | Instruction-guided editing | Maximizes latent distance under blur, rotation and crop; l-inf 4/255, up to 30 steps | Lower similarity of edits than PhotoGuard; removing EOT weakens it | No black-box online editors | full |
| [Lo 2024](https://doi.org/10.1109/cvpr52733.2024.02309) | CVPR | Diffusion image editing | Memory-efficient attack on cross-attention | Title and record only | not checked | record |
| [Choi 2025](https://arxiv.org/abs/2410.05694) | ICLR | Diffusion inpainting | Attacks the first denoising step, with mask augmentation | Stronger than PhotoGuard at about 11 s against 90 s | Closed-source editors and personalization not covered | abstract |
| [Bala 2025](https://doi.org/10.1109/iccv51701.2025.01754) | ICCV | Diffusion editing and inpainting | Optimizes quantized DCT coefficients inside the JPEG pipeline, minimizing the latent norm; 1,000 steps | JPEG-domain perturbations are designed to survive JPEG 65 to 95 | Numbers for JPEG only in a figure | full |
| [Wang 2025](https://doi.org/10.1109/cvpr52734.2025.02217) | CVPR | Diffusion face editing | Destroys biometric similarity of edited faces (FaceLock) | Argues for identity-based evaluation of protection | not checked | abstract |
| [Ahn 2025](https://doi.org/10.1109/cvpr52734.2025.02682) | CVPR | Personalized mimicry | Pre-trained mixture of perturbations chosen by latent clustering | 2.9 s on an M1 Max CPU against 370 s for PhotoGuard at 512 px | Some visible distortion; resolution must be matched | full |
| [Kim 2025](https://arxiv.org/abs/2511.00143) | NeurIPS | Diffusion editing | Per-region Gaussian blur of the noise, tuned by a power-spectrum loss | Keeps 92.9% of FID-based protection after purification, baselines 38.5 to 48.4% | Copies already public stay unprotected; manual editing not stopped | full |
| [Ozden 2026](https://arxiv.org/abs/2411.17957) | ICLR | Diffusion inpainting | Feed-forward UNet++ immunizer trained through an inpainting model | 0.07 s per image; SSIM of edits 0.519 without and 0.530 with JPEG | Each editing tool needs its own training | full |
| [Fardin 2026](https://arxiv.org/abs/2604.18537) | arXiv (preprint) | Personalized generation | Differentiable JPEG with straight-through rounding and a quality curriculum; eps 8/255 | 91.3% JPEG survival rate at 32.7 dB PSNR | Four images; the loss is only a proxy for protection | abstract |
| [Sun 2026](https://doi.org/10.1145/3767308.3836342) | ACM MM | Editing and talking-face generation | Tests defenses under JPEG 75, 0.5x resize and the two combined | JPEG followed by resizing nearly cancels DF-RAP (SSIM 0.51 to 0.88) | One two-step chain; screenshots not tested | full |
| [Nasery 2026](https://arxiv.org/abs/2606.26199) | arXiv (preprint) | Commercial image editors | Perturbs the image so that the editor's moderation filter refuses it | Reported robust to JPEG 50 and a simulated screenshot (72% worst case) | not checked | abstract |
| [Lee 2026](https://arxiv.org/abs/2602.14679) | ECCV | Diffusion editing | One image-agnostic perturbation with a semantic target | A universal perturbation can immunize images against editing | not checked | abstract |
| [Guo 2026](https://arxiv.org/abs/2610.07464) | arXiv (preprint) | Diffusion-transformer editing | Worst-case optimization over resize scales on the FLUX.2 VAE; eps 4/255, 200 steps | Worst-case LPIPS 0.463 against 0.192 for Mist + EOT; falls to 0.150 with JPEG 75 | One VAE family per run; 176 s on an L40S GPU | full |
| [Lee 2026](https://arxiv.org/abs/2612.15036) | arXiv (preprint) | Editing, inpainting, image-to-video | Attacks the earliest VAE block of one surrogate; eps 12/255, 50 steps | Early features transfer across SD1.4, SD3 and FLUX.1 and keep about 95% after purification | Single surrogate per run; about 6 s on an unstated GPU | full |
| [Pleimling 2026](https://doi.org/10.1109/satml68715.2026.00050) | IEEE SaTML | Attacks on protections | Re-uses off-the-shelf image-to-image models as denoisers | General image models remove many protective perturbations | not checked | abstract |
| [Li 2024](https://arxiv.org/abs/2402.01239) | arXiv (preprint) | Video editing | Protection for video built with efficiency in mind | Image methods applied frame by frame leave efficiency and effectiveness gaps | not checked | abstract |
| [Fernandez 2023](https://arxiv.org/abs/2303.15435) | ICCV | Provenance of generated images | Fine-tunes the latent decoder to embed a watermark | Over 90% detection on images cropped to 10% at a false-positive rate below 1e-6 | not checked | abstract |
| [Nguyen-Le 2025](https://doi.org/10.1145/3771296) | ACM Comput. Surv. | Survey | Survey of disruption and watermarking defenses | Organizes proactive deepfake defense | not checked | record |
| [Zhang 2026](https://arxiv.org/abs/2608.04314) | arXiv (preprint) | Survey | Survey of protective perturbations over the content lifecycle | Connects recognition, training, generation and audit protections | not checked | abstract |
| [Umbach 2024](https://doi.org/10.1145/3613904.3642382) | CHI | Harm evidence | Survey of over 16,000 respondents in 10 countries | 2.2% of respondents reported victimization by non-consensual synthetic intimate imagery | Self-report survey | abstract |


Coverage: Papers marked as read in full came through an automatic account of their full text, not the text itself, so check an exact number against the paper before you reuse it. The start of the text was read for six long papers whose appendices were cut off (PhotoGuard, DCT-Shield, BlurGuard, Baek et al., Lee et al. 2026 and MetaCloak, the last counted as not read in full). IEEE Xplore, the ACM Digital Library and Google Scholar were not searched directly; their papers were reached through OpenAlex, SciSpace, Lacuna, arXiv and Crossref.
