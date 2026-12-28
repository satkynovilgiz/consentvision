# Study guide: explain and defend this project

Read this before you present. If you cannot answer a question here in your own words, do not put that claim on a slide.

## The idea in five steps
1. Latent diffusion editors do not work on pixels. They first squeeze the photo into a small grid of numbers, the *latent*.
2. If a tiny pixel change moves the latent a long way, the editor starts from the wrong picture.
3. We find that change by gradient ascent: ask the encoder which direction in pixel space moves the latent most, take a small step, repeat 40 times, and never change a pixel by more than 8 levels of 255.
4. Compression removes fine detail, so a change made of fine detail disappears. We put simulated compression inside the loop, so only directions that survive it are rewarded.
5. We score protected against unprotected copies after the same treatment. Otherwise JPEG damage would look like protection.

## Terms
- **l-infinity budget, 8/255:** the largest change allowed at any one pixel.
- **PGD:** projected gradient descent. Step, then clip back into the budget.
- **EOT:** expectation over transformation. Average the objective over random transformations by sampling one per step.
- **Straight-through rounding:** round in the forward pass, pretend it was the identity in the backward pass, because rounding has no useful gradient.
- **LPIPS:** distance between deep features of two images. 0 means identical.
- **Bootstrap interval:** resample the 50 images with replacement 10,000 times and take the middle 95% of the means.
- **Cohen's d_z:** mean paired difference divided by the standard deviation of the differences.
- **Holm correction:** makes several p-values honest together by multiplying the smallest by the number of tests, the next by one less, and so on.

## Questions you should expect
**Is this a new method?** No. Compression-aware training (DF-RAP, MetaCloak-JPEG), latent ensembles (LEAT) and encoder attacks (PhotoGuard) exist. The contribution is the controlled measurement, and a CPU implementation that makes it cheap to repeat.

**Then why does your method lose to EditShield-style?** At the same pixel budget it does: 0.110 against 0.097. Our budget map deliberately spends less on smooth areas, and our sampling splits 40 steps over four models. At equal visibility an exploratory check on eight images favors ours slightly. Do not present that as proven.

**Did PhotoGuard fail?** Our *re-implementation* of its encoder objective, on a distilled encoder, with 40 steps and half its budget, lost its advantage after sharing. The original uses 200 steps, 16/255 and also has a stronger diffusion attack. Say "PhotoGuard-style".

**Why random noise?** Any change moves the latent. Without the control, a score of 0.040 looks like leftover protection. With it, you see it is what noise would give.

**You never ran a diffusion edit. Why should I believe this matters?** Fair. The latent is the only thing the editor receives of your photo, so a latent that barely moved cannot give much protection. That is why the negative result is stronger than the positive one. A latent that did move may still be edited well. That needs the GPU experiment.

**Why synthetic faces?** No consent problem, no minors, open license. The cost is realism: results may differ on real photos.

**Isn't SD3 both the source of the images and a target?** Yes. It is listed as a limitation.

**Did you peek?** The protocol was committed before the evaluation run. One amendment reduced two side experiments for time after four images, before any result was viewed. The commit history shows both.

**What would change your mind?** If the notebook shows that perturbations which move the distilled latent do not move the original VAE latent, the positive claims fall.

**Can this stop deepfakes?** No. It can raise the effort for some tools on some copies. Say so before anyone asks.

## Check yourself
Open `src/protection/__init__.py` and point to the line that (a) enforces the budget, (b) picks the latent space, (c) simulates sharing. Then change `eps`, predict what happens to LPIPS and to protection, and run it in the app.
