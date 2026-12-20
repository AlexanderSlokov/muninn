# Changelog

This file follows the [Keep a Changelog](https://keepachangelog.com/) format.

## [Unreleased]

### Added

- Build the gallery index with one command: `uv run build_index.py`. The command downloads Caltech-101, calculates a CLIP ViT-B/32 vector for each gallery image, and saves the index. You do this one time, so the GPU does not repeat the work for each demo.
- Find similar images on a local page: `uv run app.py`. Upload an image or select a sample. The page shows the 10 most similar images with their cosine similarity.
- Keep 5 images of each class out of the gallery with a fixed random seed. All team members get the same query images.
- Use the CPU automatically when the GPU is not available.

### Changed

- Move the specification to `docs/references/image-search-engine-spec.md`.
