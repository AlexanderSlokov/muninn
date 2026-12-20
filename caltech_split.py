"""Caltech-101 download and the fixed split into query images and gallery."""

import random
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from torchvision.datasets import Caltech101

DATA_ROOT = Path(__file__).parent / "data"
IMAGE_ROOT = DATA_ROOT / "caltech101" / "101_ObjectCategories"
QUERIES_PER_CLASS = 5
SPLIT_SEED = 2026


class ImageSplit(NamedTuple):
    """Paths relative to the image root. The parent folder name is the label."""

    queries: list[str]
    gallery: list[str]


def download_caltech(data_root: Path = DATA_ROOT) -> None:
    """Download Caltech-101 if it is not on the disk.

    Example: `download_caltech()`
    """
    Caltech101(root=str(data_root), download=True)


def list_labeled_images(image_root: Path = IMAGE_ROOT) -> list[str]:
    """List the images as sorted POSIX paths, so that each computer gets the same order.

    Example: `list_labeled_images()[0]` gives `"Faces/image_0001.jpg"`.
    """
    paths = (path.relative_to(image_root) for path in image_root.glob("*/*.jpg"))
    # BACKGROUND_Google contains unrelated images, so it is not an object class.
    return sorted(p.as_posix() for p in paths if p.parts[0] != "BACKGROUND_Google")


def split_queries_from_gallery(
    image_paths: Sequence[str],
    queries_per_class: int = QUERIES_PER_CLASS,
    seed: int = SPLIT_SEED,
) -> ImageSplit:
    """Keep some images of each class out of the gallery, to use as query images.

    Example: `split_queries_from_gallery(list_labeled_images()).queries`
    """
    paths_by_label: defaultdict[str, list[str]] = defaultdict(list)
    for path in sorted(image_paths):
        paths_by_label[path.split("/")[0]].append(path)
    generator = random.Random(seed)
    queries: set[str] = set()
    for label_paths in paths_by_label.values():
        queries.update(generator.sample(label_paths, queries_per_class))
    gallery = [path for path in sorted(image_paths) if path not in queries]
    return ImageSplit(sorted(queries), gallery)
