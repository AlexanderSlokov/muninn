# Backlog

Target version: 0.1.0. Complete these tasks before the meeting with the teacher on 2026-12-22.

## Feature extractors

### Add the HSV color histogram and DINOv2 feature extractors

- **Files:** `extractors.py`, `build_index.py`, `tests/test_image_search.py`
- **Dependencies:** none
- **Done when:** `build_index.py` makes one index for each of the three extractors.

## Demo page

### Let the user select the feature extractor on the demo page

- **Files:** `app.py`, `tests/test_image_search.py`
- **Dependencies:** Add the HSV color histogram and DINOv2 feature extractors
- **Done when:** the user can select an extractor, and the page shows the results of that extractor.

## Evaluation

### Write the evaluation script and make the first comparison table

- **Files:** `evaluate.py`, `tests/test_evaluate.py`
- **Dependencies:** Add the HSV color histogram and DINOv2 feature extractors
- **Done when:** one command writes a CSV file with Precision@10, mAP, the index time, and the query time for each extractor.
