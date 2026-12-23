# Changelog

This file follows the [Keep a Changelog](https://keepachangelog.com/) format.

## [Unreleased]

### Added

- Build the gallery index with one command: `uv run build_index.py`. The command downloads Caltech-101, calculates a CLIP ViT-B/32 vector for each gallery image, and saves the index. You do this one time, so the GPU does not repeat the work for each demo.
- Find similar images on a local page: `uv run app.py`. Upload an image or select a sample. The page shows the 10 most similar images with their cosine similarity.
- Keep 5 images of each class out of the gallery with a fixed random seed. All team members get the same query images.
- Use the CPU automatically when the GPU is not available.
- Run the prototype without a Python installation: `docker run -p 7860:7860 ghcr.io/alexanderslokov/muninn:latest`. The first start builds the index. Two volumes keep the images and the index for later starts. Add `--gpus all` to use an NVIDIA GPU.
- Read `README.md` to run the prototype and to try the search.

### Changed

- Move the specification to `docs/references/image-search-engine-spec.md`.
