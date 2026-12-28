# ConsentVision

**Robust Image Protection Against Non-Consensual Deepfakes in Social Media**

Ilgiz Satkynov, Independent Computer Vision Researcher | Apart Research Community Member. AI Safety & Digital Privacy

ConsentVision asks a practical question: if you protect a photo against AI editing before you post it, how much protection is left after the photo has been uploaded, screenshotted and uploaded again? The repository holds a CPU-only protection prototype, a pre-specified evaluation, all raw measurements, and the paper and posters.

> **This is a research prototype, not a safety tool.** Protection is partial, does not reach copies that are already public, and can be removed on purpose.

![Method](figures/fig02_architecture.png)

## Verified results

50 synthetic adult portraits, four latent spaces, equal budget (8/255) and equal steps (40). Higher is stronger protection. The score is the LPIPS distance between what an autoencoder makes of the protected and the unprotected copy.

| Condition | Before sharing | After upload, screenshot, re-upload | Visible change (LPIPS) |
|---|---|---|---|
| Random noise (control) | 0.125 | 0.037 | 0.093 |
| PhotoGuard-style | 0.138 | 0.040 | 0.074 |
| EditShield-style | 0.140 | **0.103** | 0.117 |
| ConsentVision | 0.114 | 0.090 | 0.089 |

- After sharing, the PhotoGuard-style attack is no better than random noise.
- ConsentVision keeps 79% of its effect. Averaged over the single-upload and full-chain channels, it scores 2.3 times as high as the PhotoGuard-style attack.
- The EditShield-style baseline protects more than ConsentVision, also on unseen models, with a more visible change.
- Sampling four latent spaces did not help. One space with simulated sharing did as well on the other three and better on its own.
- No method hid identity: a face recognizer still matched 97% of shared ConsentVision copies, the same as without protection. A pixel-space GAN edit barely changed.

![Before and after](figures/fig03_original_vs_protected.png)

The baselines are re-implementations of published objectives on distilled encoders. They do not rank the original systems.

## What was not tested

Full diffusion edits, the original (undistilled) VAEs, real platforms, real people's photos, and video. `notebooks/gpu_diffusion_editing.ipynb` covers the first two and **has not been executed**.

## Install

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash scripts/download_assets.sh   # about 150 MB of third-party weights and CC0 portraits, checksummed
pytest -q
```

Python 3.10 or later. No GPU needed. Peak memory is about 1 GB at 256 px.

## Try it

```bash
python demo/app.py                # http://127.0.0.1:7860, runs entirely on your computer
```

![App](docs/app_screenshot.png)

## Reproduce

```bash
python experiments/run.py configs/pilot.yaml      # development images only
python experiments/run.py configs/main.yaml       # about 1 h on two CPU cores
python experiments/run.py configs/ablation.yaml   # about 30 min
python experiments/run.py configs/budget.yaml     # about 15 min
python experiments/timing.py                      # on an idle machine
python experiments/analyze.py                     # results/summary.json and test tables
python -m src.visualization.results && python -m src.visualization.diagrams
python scripts/make_tables.py && paper/build.sh
python poster/charts.py && python poster/build_poster.py
```

Runs resume where they stopped. Seeds are fixed. Delete a folder in `results/` to run it again. The design, hypotheses and tests are in [`docs/protocol.md`](docs/protocol.md), committed before the evaluation run.

## Layout

| Path | Contents |
|---|---|
| `src/protection` | the four conditions behind one shared optimizer |
| `src/preprocessing` | image loading, data split, sharing channels, differentiable JPEG |
| `src/metrics`, `src/evaluation` | quality, latent and identity metrics; paired evaluation and statistics |
| `src/visualization`, `figures` | code and SVG, PDF, PNG exports of every figure |
| `configs`, `experiments`, `results` | run definitions, runners, raw CSV files |
| `literature` | 48 reviewed papers with notes and a gap analysis |
| `paper`, `poster`, `presentation` | manuscript, posters in all formats, slides (PDF) and talk script |
| `docs` | protocol, methodology, ethics, journal, study guide, outreach texts |

## Data

Synthetic portraits from [faker-js/assets-person-portrait](https://github.com/faker-js/assets-person-portrait) (CC0, made with Stable Diffusion 3). See [`datasets/README.md`](datasets/README.md).

## Ethical use

Use this to protect your own photos or photos you have permission to process. Do not use the measurements to help remove someone's protection. See [`docs/ethics.md`](docs/ethics.md).

## License and citation

Code: MIT. Two model definition files keep their own MIT notices. Third-party weights are downloaded from their sources and not redistributed; their licenses are listed in [`docs/third_party.md`](docs/third_party.md). To cite, see [`CITATION.cff`](CITATION.cff).

**Status:** preliminary, not peer reviewed. This research was conducted independently by Ilgiz Satkynov, a member of the [Apart Research](https://apartresearch.com/) community. Community membership does not imply institutional sponsorship or endorsement. An AI assistant was used for literature search, code, experiments, analysis and drafting; see [`docs/research_journal.md`](docs/research_journal.md).
