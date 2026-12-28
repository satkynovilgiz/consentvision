# Outreach texts

Nothing here has been posted. Add links only after the repository is public.

## 60-second pitch
When you post a photo, anyone can ask an AI to change it. Researchers have found a clever defense: add a tiny change that you barely see but that confuses the AI. I wanted to know whether it still works after real life happens to the photo, so I put protected photos through an upload, a screenshot and another upload. One well-known type of protection dropped to the level of random noise. My prototype, ConsentVision, rehearses that journey while it builds the protection, and it kept about 79 percent of its effect on an ordinary processor. It isn't the strongest approach I tested, and it doesn't make a photo safe. What I'd like people to take away is that protection should be judged on the copy that spreads, not the file on your laptop. My next step is testing it with full AI editors, and I'm looking for GPU time and critical readers.

## LinkedIn announcement
Can a photo carry its own protection against AI editing, and does any of it survive social media?

I tested three protection approaches on 50 synthetic portraits through a simulated upload, screenshot and re-upload.

What I found:
- A PhotoGuard-style protection ended up no better than random noise.
- ConsentVision, my prototype that practices for sharing, kept 79% of its effect.
- An EditShield-style approach was stronger than mine, with a more visible change.
- One of my main design ideas, attacking four AI models in turn, did not help.

This tests how AI models read a photo, not finished edits, and no method makes a photo safe. I'm a member of the Apart Research community. This is my own independent work, not an Apart Research publication, and it has not been peer reviewed. I used an AI assistant for literature search, code, analysis and drafting.

If you work on image protection or can share GPU time, I would value your criticism.

#ComputerVision #AISafety #Privacy

## Community project proposal (Apart Research)
*Send as an individual community member's proposal. It claims no sponsorship or endorsement.*

**Project:** ConsentVision, a test of whether photo protection survives sharing. **Proposed by:** Ilgiz Satkynov, Independent Computer Vision Researcher | Apart Research Community Member.
**Where it stands:** a pre-specified CPU study on 50 synthetic portraits, with open code and mixed results. **What is missing:** tests with full diffusion editors.
**What collaborators could do:** run the prepared GPU notebook; review the statistics; test the simpler one-encoder design on unused portraits; help plan an ethically reviewed study with consenting participants.
**Time:** eight weeks, one call a week. **Rules:** synthetic or consented images only, harmless edits only, negative results are published, contributors are credited by role.

## GitHub description
How much photo protection against AI editing survives an upload, a screenshot and a re-upload? CPU-only prototype, pre-specified study, raw data and paper.

Topics: `computer-vision` `ai-safety` `privacy` `adversarial-examples` `diffusion-models` `deepfake-defense` `reproducible-research`

## Portfolio description
**ConsentVision.** I studied whether photo protection against AI editing still works after social media has processed the image. I built a local prototype in PyTorch, fixed the hypotheses before the experiment, and compared three protection objectives with a noise control on 50 synthetic portraits and four model families. One popular approach lost its whole advantage after sharing; mine kept 79% of its effect but was not the strongest. The project includes a paper, a tested code base and a local app. Tools: Python, PyTorch, OpenCV, Gradio. Independent work by a member of the Apart Research community, not peer reviewed, made with documented AI assistance.
