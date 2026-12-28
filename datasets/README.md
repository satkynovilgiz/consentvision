# Data

`scripts/download_assets.sh` fetches 200 portraits (512 px) and their metadata from `faker-js/assets-person-portrait` into `datasets/portraits/`. They are AI-generated and released under CC0 1.0.

- **Exclusions:** every portrait whose prompt states an age under 25, and `male_34` (bare chest). 178 remain.
- **Split:** sorted by SHA-1 of the id. First 24: development. Other 154: evaluation. Code: `src/preprocessing/__init__.py`.
- **Used so far:** 12 development images (pilot) and the first 50 evaluation images. Two more serve as example pictures on the poster and were never scored: `male_4` (prompt age 25, from the evaluation split) and `female_1` (prompt age 22, outside the study because of the age rule). The other 103 evaluation images are untouched. Keep them for a confirmatory test.
- **Not used:** COCO, Open Images and portrait photo sets contain real people and need per-image license and age checks. No image was scraped from social media.
- **Limits:** the sex and country words are prompt text, not facts about people.
