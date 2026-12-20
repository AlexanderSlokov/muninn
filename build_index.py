"""Build the gallery index. Run it one time: `uv run build_index.py`."""

import time
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from PIL import Image

from caltech_split import (
    IMAGE_ROOT,
    download_caltech,
    list_labeled_images,
    split_queries_from_gallery,
)
from extractors import (
    ClipExtractor,
    FloatMatrix,
    ImageFeatureExtractor,
    select_torch_device,
)
from gallery_index import INDEX_ROOT, GalleryIndex

BATCH_SIZE = 32
BATCHES_PER_REPORT = 25


def load_rgb_image(image_file: Path) -> Image.Image:
    """Open an image as RGB, because Caltech-101 also contains grayscale images.

    Example: `load_rgb_image(IMAGE_ROOT / "Faces/image_0001.jpg")`
    """
    with Image.open(image_file) as image:
        return image.convert("RGB")


def extract_gallery_vectors(
    extractor: ImageFeatureExtractor, image_root: Path, image_paths: Sequence[str]
) -> FloatMatrix:
    """Calculate the vectors in small batches, to stay in the limits of a 4 GB GPU.

    Example: `extract_gallery_vectors(extractor, IMAGE_ROOT, split.gallery)`
    """
    batches: list[FloatMatrix] = []
    for start in range(0, len(image_paths), BATCH_SIZE):
        batch_paths = image_paths[start : start + BATCH_SIZE]
        batches.append(
            extractor.extract([load_rgb_image(image_root / p) for p in batch_paths])
        )
        if len(batches) % BATCHES_PER_REPORT == 0:
            print(
                f"{start + len(batch_paths)} of {len(image_paths)} images are complete."
            )
    return np.concatenate(batches)


def main() -> None:
    """Download the images, calculate the vectors, and save the index."""
    download_caltech()
    gallery_paths = split_queries_from_gallery(list_labeled_images()).gallery
    device = select_torch_device()
    extractor = ClipExtractor(device)
    print(f"Device: {device}. Gallery: {len(gallery_paths)} images.")
    start_time = time.perf_counter()
    vectors = extract_gallery_vectors(extractor, IMAGE_ROOT, gallery_paths)
    elapsed_seconds = time.perf_counter() - start_time
    index_folder = INDEX_ROOT / extractor.name
    GalleryIndex(vectors, gallery_paths).save(index_folder)
    print(f"The vectors took {elapsed_seconds:.1f} s. The index is in {index_folder}.")


if __name__ == "__main__":
    main()
