# Experimental protocol

Written and committed on 27 December 2026, after the pilot and **before any evaluation image was processed**.

## Question
At equal per-pixel budget and equal optimization steps, how much protection survives ordinary re-sharing, how far does it carry to latent spaces that were not attacked, and what does it cost in visible change and time?

## Data
Synthetic portraits from `faker-js/assets-person-portrait` (CC0, generated with Stable Diffusion 3). Portraits whose generation prompt states an age under 25 are excluded, and one bare-chested image. The remaining 178 are ordered by SHA-1 of their id: 24 development, 154 evaluation. The pilot used the first 12 development images. The study uses the first 50 evaluation images; ablation and budget runs use the first 20 and 10 of the same images.

**Sample size.** 50 pairs detect a paired standardised effect of about d_z = 0.40 with 80% power (two-sided, alpha 0.05). The number was limited by CPU time (about 75 s per image).

## Conditions (all: l-inf 8/255, 40 steps, same step-size schedule, 256 x 256 px, 8-bit output)
| Condition | Objective |
|---|---|
| Unprotected | reference for every score |
| Noise | random sign noise at the same budget; no optimization |
| PhotoGuard-style | encoder attack towards a gray-image latent, SD 1.x space |
| EditShield-style | latent displacement with blur, rotation and crop, SD 1.x space |
| ConsentVision | latent displacement with sampled latent space, sampled re-sharing chain, perceptual budget map and gradient smoothing |

The two baselines are re-implementations of published objectives on a distilled encoder. They are not the authors' code or settings, and results do not rank the original systems.

## Independent variables
Condition; channel (none, JPEG q75, WebP q75, upload, screenshot, upload-screenshot-upload); latent space (SD 1.x, SDXL, SD3, FLUX.1).

## Outcomes
- **Primary:** round-trip LPIPS between the protected and the unprotected image after the same channel and the same autoencoder, averaged over the four spaces and the two re-sharing channels (upload, chain).
- Secondary: latent displacement; round-trip SSIM; SFace cosine similarity to the original; LPIPS between stylized outputs of an AnimeGANv2 generator (a pixel-space GAN edit).
- Quality: PSNR, SSIM, LPIPS, SFace similarity of the protected image. Cost: seconds per image, peak memory.

## Hypotheses (each can fail)
- **H1 Persistence.** ConsentVision has a higher primary outcome than the PhotoGuard-style baseline.
- **H2 Against the strongest baseline.** The primary outcome differs between ConsentVision and the EditShield-style baseline. Two-sided: the pilot showed them close (0.103 and 0.109).
- **H3 Quality.** ConsentVision has a lower input LPIPS than the EditShield-style baseline at the same budget.
- **H4 Generalization.** In a latent space that no method attacked, leave-one-out ConsentVision beats both baselines after the chain. SD 1.x is left out because both baselines attack it directly.
- **H5 Scope limit.** No latent-space method disrupts the pixel-space GAN edit by more than LPIPS 0.05.

## Configuration choice from the pilot
Rule: among ConsentVision variants whose mean input LPIPS does not exceed that of the most visible baseline (EditShield-style, 0.123), take the one with the highest primary outcome. Two of four variants qualified (budget map without and with gradient smoothing: primary outcome 0.084 and 0.104). Smoothing was selected.

## Analysis
The image is the unit of analysis: spaces and channels are averaged within an image first. Paired mean differences with 10,000-sample percentile bootstrap 95% intervals, Cohen's d_z, and two-sided Wilcoxon signed-rank tests with Holm correction over H1 to H4 (H4 counts as two tests). Everything else is exploratory and reported without significance claims.

## Known limits, stated in advance
Encoding is one stage of an editor. No diffusion edit is run, because this machine has no GPU and cannot download full diffusion models. `notebooks/gpu_diffusion_editing.ipynb` holds the unexecuted follow-up. Channels are simulations, not measurements of a named platform.

## Amendment 1 (27 December 2026, 4 of 50 main images processed, no outcome inspected)
The machine is slower than planned (90 to 110 s per image). To keep the main sample at 50, the ablation and leave-one-out run was cut from 20 to 14 images and the budget run from 10 to 8. Hypotheses, outcomes and tests are unchanged.

## Erratum
The pilot values quoted above were averaged from rounded numbers. Unrounded, the eligible variants score 0.083 and 0.103, and the EditShield-style baseline 0.109. The selection is unchanged.
