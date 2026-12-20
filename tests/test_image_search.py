"""Fast tests. They use a fake extractor, so they need no model and no download."""

from collections.abc import Sequence
from pathlib import Path

import gradio as gr
import numpy as np
import pytest
from PIL import Image

from app import find_similar_images, pick_sample_queries
from build_index import BATCH_SIZE, extract_gallery_vectors, load_rgb_image
from caltech_split import list_labeled_images, split_queries_from_gallery
from extractors import FloatMatrix
from gallery_index import GalleryIndex

COLORS = {"red": (255, 0, 0), "green": (0, 255, 0), "blue": (0, 0, 255)}


class FakeMeanColorExtractor:
    """Uses the mean color of an image as its vector."""

    name = "fake-mean-color"

    def extract(self, images: Sequence[Image.Image]) -> FloatMatrix:
        means = np.stack([np.asarray(i, dtype=np.float32).mean((0, 1)) for i in images])
        return means / np.linalg.norm(means, axis=1, keepdims=True)


@pytest.fixture
def color_root(tmp_path: Path) -> Path:
    """Make an image folder with 20 images for each color."""
    for label, color in COLORS.items():
        (tmp_path / label).mkdir()
        for number in range(20):
            Image.new("RGB", (8, 8), color).save(tmp_path / label / f"{number:02}.jpg")
    return tmp_path


def build_color_index(root: Path) -> GalleryIndex:
    paths = list_labeled_images(root)
    return GalleryIndex(
        extract_gallery_vectors(FakeMeanColorExtractor(), root, paths), paths
    )


def test_split_is_repeatable_and_has_no_overlap(color_root: Path) -> None:
    paths = list_labeled_images(color_root)
    split = split_queries_from_gallery(paths)
    assert split == split_queries_from_gallery(list(reversed(paths)))
    assert len(split.queries) == 15
    assert not set(split.queries) & set(split.gallery)
    assert sorted(split.queries + split.gallery) == paths


def test_background_folder_is_not_a_class(color_root: Path) -> None:
    (color_root / "red").rename(color_root / "BACKGROUND_Google")
    labels = {path.split("/")[0] for path in list_labeled_images(color_root)}
    assert labels == {"green", "blue"}


def test_vectors_keep_the_image_order_across_batches(color_root: Path) -> None:
    paths = list_labeled_images(color_root)
    assert len(paths) > BATCH_SIZE
    vectors = extract_gallery_vectors(FakeMeanColorExtractor(), color_root, paths)
    assert vectors.shape == (60, 3)
    assert vectors[0].argmax() == 2  # blue is the first label
    assert vectors[-1].argmax() == 0  # red is the last label


def test_saved_index_gives_the_same_results(color_root: Path, tmp_path: Path) -> None:
    index = build_color_index(color_root)
    folder = tmp_path / "chỉ mục"  # regression: FAISS cannot open non-ASCII paths
    index.save(folder)
    query = np.array([[0, 1, 0]], dtype=np.float32)
    assert GalleryIndex.load(folder).search(query, 5) == index.search(query, 5)


def test_search_limits_k_to_the_gallery_size(color_root: Path) -> None:
    query = np.array([[1, 0, 0]], dtype=np.float32)
    matches = build_color_index(color_root).search(query, 1000)
    assert len(matches) == 60
    assert matches[0].similarity >= matches[-1].similarity


def test_invalid_input_gives_clear_errors(color_root: Path, tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="k=0"):
        build_color_index(color_root).search(np.ones((1, 3), dtype=np.float32), 0)
    with pytest.raises(ValueError, match="one row for each image path"):
        GalleryIndex(np.ones((2, 3), dtype=np.float32), ["only-one.jpg"])
    with pytest.raises(FileNotFoundError, match="build_index.py"):
        GalleryIndex.load(tmp_path / "missing")


def test_grayscale_image_becomes_rgb(tmp_path: Path) -> None:
    Image.new("L", (8, 8)).save(tmp_path / "gray.jpg")
    assert load_rgb_image(tmp_path / "gray.jpg").mode == "RGB"


def test_page_search_returns_files_with_captions(color_root: Path) -> None:
    index = build_color_index(color_root)
    query = Image.new("RGBA", (8, 8), (0, 0, 255, 255))
    extractor = FakeMeanColorExtractor()
    results = find_similar_images(query, 10, extractor, index, color_root)
    assert len(results) == 10
    assert all(Path(file).exists() for file, _ in results)
    assert all(caption.endswith("blue") for _, caption in results)


def test_page_search_without_image_gives_an_error(color_root: Path) -> None:
    index = build_color_index(color_root)
    with pytest.raises(gr.Error, match="no query image"):
        find_similar_images(None, 10, FakeMeanColorExtractor(), index, color_root)


def test_samples_are_not_in_the_gallery(color_root: Path) -> None:
    gallery = split_queries_from_gallery(list_labeled_images(color_root)).gallery
    gallery_files = {str(color_root / path) for path in gallery}
    assert not gallery_files & set(pick_sample_queries(color_root))
