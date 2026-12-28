# Three-minute talk

ConsentVision: Robust Image Protection Against Non-Consensual Deepfakes in Social Media. 409 words, about three minutes. The same text is in the speaker notes of the slides.

**Slide 1. ConsentVision**

Hello, I'm Ilgiz Satkynov. My question is simple: can a photo carry its own protection against AI editing, and is any of it left once social media has processed the photo?

**Slide 2. Image abuse with AI is already happening**

This matters because the harm is real. In a survey across ten countries, about one person in fifty reported being a victim. Most tools act after the image has spread. I looked at protection that is added before you post.

**Slide 3. The copy that spreads is not the file you protected**

Here is the difficulty. The defense is a faint change to the pixels. But an upload resizes and compresses the photo, a screenshot samples it again, and the next upload compresses it once more. The AI editor sees only that last copy.

**Slide 4. ConsentVision rehearses the journey while it builds the change**

ConsentVision practices for that journey. It proposes a small change, simulates sharing, looks at the result through an AI encoder, and keeps what still works. It repeats that forty times. It runs on an ordinary processor. The ingredients are known. The careful test is the main contribution.

**Slide 5. The test was fixed before the results**

I wrote down the hypotheses and tests before running the evaluation. Every score compares two copies that took the same route, so damage from compression is not counted as protection. Random noise is the control.

**Slide 6. One protection fell to the level of noise. Two persisted.**

This is the main result. Open circles are before sharing, filled circles after. The PhotoGuard-style protection drops to the level of random noise. ConsentVision keeps 79 percent of its effect. The EditShield-style method ends even higher, and I'll come back to that.

**Slide 7. What the model sees, before and after sharing**

You can see it here. On the left, the photo fades in the model's view. After sharing, it is back to nearly normal. ConsentVision's effect is weaker at first but survives. The person is still recognizable, so please don't read this as safe.

**Slide 8. Stronger protection is easier to see**

Protection has a price. The EditShield-style method protects more, and it changes the photo more. The two are close to the same trade-off curve. I report this plainly: my method is not the strongest one here.

**Slide 9. What did not work, and what we did not test**

Some ideas failed. Practicing on four model families did not help. A different kind of AI barely noticed the protection, and a face recognizer still matched nearly every person. And I tested the encoding step, not finished edits, because that needs a GPU.

**Slide 10. Judge protection on the copy that spreads**

My message is this: judge protection on the copy that spreads, and compare it with noise. A protected photo may be harder to misuse, but it isn't safe. Next I want to test full AI editors. If you can share GPU time or criticism, please talk to me. Thank you.
