# Methodology in brief

The binding version is [`protocol.md`](protocol.md); the mathematics are in the paper (Method). This page maps ideas to code.

| Idea | Definition | Code |
|---|---|---|
| Score | LPIPS between decoded latents of protected and unprotected copies after the same channel | `src/evaluation/__init__.py` |
| Primary outcome | that score averaged over four spaces and the upload and chain channels, per image | `experiments/analyze.py` |
| Objective | latent displacement divided by latent variance | `src/protection/__init__.py` |
| Simulated sharing | random resize 0.5 to 1.0 and JPEG 50 to 95, one or two rounds, identity with probability 0.2 | `sample_training_chain` |
| Evaluation channels | real JPEG and WebP codecs with Pillow resampling | `CHANNELS` |
| Statistics | paired bootstrap, d_z, Wilcoxon, Holm | `src/evaluation/stats.py` |

**Metrics and why.** PSNR shows raw error and is easy to compare with other papers. SSIM adds local structure. LPIPS follows human judgments better than either. SFace similarity asks whether the person can still be recognized. Latent displacement measures what the attack optimizes, so it is reported but not used as the primary outcome.

**Controls.** Unprotected copies remove channel damage from the score. Random noise at the same budget shows what any perturbation would do. Equal steps and an identical optimizer isolate the objective.

**Confirmatory or exploratory.** Only the five tests in the protocol are confirmatory. The noise comparison, budget curve, equal-visibility check, ablation intervals and group summaries are exploratory.
