# Research journal

All entries: 27 December 2026. **Who did what:** Ilgiz Satkynov set the topic, mission, title, research challenges, ethical limits and deliverables. The AI assistant (Claude) proposed the design below and wrote the code, ran the experiments and drafted the texts at his request. He should review each decision and record here where he agrees or changes it.

| # | Decision or event | Reason and evidence |
|---|---|---|
| 1 | No full diffusion models | No GPU, and model hosts are not reachable from the workspace. Distilled autoencoders (TAESD) were, so the study measures the encoding stage. |
| 2 | Synthetic portraits, prompt age 25 or over | No consent issue. First threshold was 21; raised to 25 after viewing the images, for a safety margin. |
| 3 | Dropped any "new method" claim | The literature search found DF-RAP, LEAT, EOLT, MetaCloak-JPEG and four 2026 papers on the same questions. |
| 4 | Added a random-noise control | In a one-image smoke test noise already moved the latent (0.44 in SD 1.x). |
| 5 | Added gradient smoothing | Idea from the finding that low-frequency noise survives (BlurGuard). Pilot: primary outcome 0.083 to 0.103. |
| 6 | Froze the protocol | Commit made before the evaluation run. |
| 7 | Amendment 1 | Runs were slower than planned. Ablation cut to 14 images, budget run to 8. |
| 8 | **H1 and H3 supported** | See `results/tests_prespecified.csv`. |
| 9 | **H2 went to the baseline, H4 refuted** | EditShield-style is stronger at equal budget and on held-out spaces. |
| 10 | **Failed idea: sampling four latent spaces** | One space did as well elsewhere and better at home. |
| 11 | Did not switch the method to the better ablation variant | That would reuse the evaluation images. 104 portraits were kept at the time (103 since one became a poster example) for a fair test. |

**Dead ends.** 16-bit arithmetic was four times slower on this CPU. AlexNet weights could not be fetched from the official host; an equivalent copy was taken from the `lpips_jax` package, and its LPIPS heads matched the official ones exactly.

**Evidence for each conclusion**

| Conclusion | Evidence | Strength |
|---|---|---|
| PhotoGuard-style loses its advantage after sharing | 50 images, difference to noise 0.001 [-0.002, 0.003] | strong at the encoder stage |
| ConsentVision persists | 50 of 50 images above PhotoGuard-style | strong at the encoder stage |
| EditShield-style is stronger at equal budget | 50 images; also 14 held-out | strong for these re-implementations |
| Trade-off slightly favors ConsentVision at equal visibility | 8 images, exploratory | weak |
| Encoders sampled together do not help | 14 images, exploratory | moderate |
| Protection stops edits | none | **not claimed** |

**Note on version history.** The first two commits in this repository, the protocol and the amendment, were made before the evaluation results existed. The results were added in the third commit.

**Affiliation line.** On 27 December 2026 the author stated that he is a member of the Apart Research community and asked for "Apart Research Community Member" on all materials. This research was conducted independently by Ilgiz Satkynov, a member of the Apart Research community. Community membership does not imply institutional sponsorship or endorsement.
