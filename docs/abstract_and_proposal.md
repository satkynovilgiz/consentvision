# Research abstract

Small, bounded changes to a photo can disrupt AI image editors, so people might protect their pictures before posting them. Social media, however, resizes and compresses every image. We measured how much protection is left after an upload, a screenshot and a second upload. The study used 50 synthetic adult portraits, distilled autoencoders for four generative model families, equal pixel budgets, a random-noise control, and hypotheses committed in advance. A protection in the style of PhotoGuard was no better than random noise after sharing. ConsentVision, a prototype that simulates sharing while it optimizes the change, kept 79% of its effect and scored 2.3 times as high as the PhotoGuard-style protection. It was not the strongest method: a protection in the style of EditShield scored higher (0.110 against 0.097), including on models that neither had attacked, but changed the photo more visibly. A central part of our design, sampling four model families during optimization, gave no benefit. No method hid the person from a face recognizer or noticeably disturbed a GAN style filter. The prototype runs on a CPU in about 13 seconds for a small photo. We tested the encoding stage of AI editors, not finished edits, so the results show what survives sharing and not that a photo is safe. We recommend that protection methods be scored on shared copies and beside a noise control. The next step is to repeat the test with full diffusion editors and harmless prompts.

# Research proposal

**Title.** ConsentVision: Robust Image Protection Against Non-Consensual Deepfakes in Social Media

**Researcher.** Ilgiz Satkynov, Independent Computer Vision Researcher | Apart Research Community Member. AI Safety & Digital Privacy

**Problem.** Anyone can now alter a public photo with a short prompt. In a ten-country survey, 2.2% of more than 16,000 respondents reported being victims of non-consensual synthetic intimate imagery (Umbach et al., 2024). Detection and takedown act after the harm. Proactive protection adds a small change to a photo so that an AI editor misreads it. Its weak point is ordinary sharing, which resizes and compresses the photo.

**What is known.** PhotoGuard showed that encoder attacks can disrupt diffusion editing. Later work added compression-aware training, model ensembles and faster generation. Independent studies show that a determined person can remove such changes. Few studies follow a protected photo through several sharing steps and across several model families with a noise control.

**What the first phase found.** On 50 synthetic portraits, a PhotoGuard-style protection fell to the level of random noise after sharing. ConsentVision kept 79% of its effect. An EditShield-style baseline was stronger and more visible. Attacking four model families in turn did not help.

**Why continue.** A clear answer helps two groups. People who consider such tools need to know what they can expect after a photo has spread. Researchers need a fair test, because protection that is scored only on the saved file can look far stronger than it is. The first phase produced the code, the controls and an untouched set of portraits, so the next phase can start at once.

**Aim of the next phase.** To find out whether protection that survives at the encoder also changes finished edits, and whether a simpler design works better.

**Questions**
1. Do changes optimized on distilled encoders move the latents of the original encoders?
2. After sharing, do protected photos give visibly different results in harmless edits (clothing color, lighting, art style) than photos with random noise?
3. Does a one-encoder design with simulated sharing, blur and smoothing beat the current version at equal visibility?

**Method.** Question 3 uses the 103 evaluation portraits that no experiment has touched, on a CPU. Questions 1 and 2 need one GPU with 16 GB of memory. The notebook is ready and has not been run. Each edit is paired by seed, and the image is the unit of analysis. Hypotheses and tests will be committed first. With 100 images, a paired effect of about d_z = 0.28 can be detected with 80% power.

**Ethics.** Only synthetic adult portraits and harmless prompts. No intimate content, no impersonation, no removal tool. Any study with real portraits needs a partner institution and ethical review.

**Risks.** Full editors may repair the damage, which would be a useful negative result. Distilled encoders may be poor stand-ins, which Question 1 tests first.

**Schedule.** Weeks 1 and 2: Question 3. Weeks 3 to 5: Questions 1 and 2. Weeks 6 to 8: analysis, revision of the paper, public release.

**Outputs.** Revised paper, open code, raw data and an updated local app with plain statements of its limits.
