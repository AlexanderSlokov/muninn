"""Exact cosine search over the gallery, with storage on the disk."""

import json
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import faiss
import numpy as np

from extractors import FloatMatrix

INDEX_ROOT = Path(__file__).parent / "indexes"


class SearchMatch(NamedTuple):
    """One result: the gallery path and its cosine similarity to the query image."""

    image_path: str
    similarity: float


class GalleryIndex:
    """A FAISS index together with the image path of each vector.

    Example: `GalleryIndex.load(INDEX_ROOT / "clip-vit-b32").search(vector, k=10)`
    """

    def __init__(self, vectors: FloatMatrix, image_paths: Sequence[str]) -> None:
        if vectors.ndim != 2 or len(vectors) != len(image_paths):
            raise ValueError(
                f"Got vectors with shape {vectors.shape}. "
                f"Expected ({len(image_paths)}, dimension): one row for each image path."
            )
        self._vectors = vectors
        self._image_paths = list(image_paths)
        # The vectors have length 1, so the inner product is the cosine similarity.
        self._faiss_index = faiss.IndexFlatIP(vectors.shape[1])
        self._faiss_index.add(vectors)

    def __len__(self) -> int:
        return len(self._image_paths)

    def search(self, query_vector: FloatMatrix, k: int) -> list[SearchMatch]:
        """Return the k most similar images, with the most similar image first."""
        if k < 1:
            raise ValueError(f"Got k={k}. Expected an integer of 1 or more.")
        query_row = query_vector.reshape(1, -1)
        scores, rows = self._faiss_index.search(query_row, min(k, len(self)))
        return [
            SearchMatch(self._image_paths[row], float(score))
            for score, row in zip(scores[0], rows[0], strict=True)
        ]

    def save(self, folder: Path) -> None:
        """Write the index, the raw vectors, and the image paths."""
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "embeddings.npy", self._vectors)
        # faiss.write_index cannot open paths with non-ASCII characters on Windows.
        # Python writes the bytes instead, so a Vietnamese folder name is safe.
        (folder / "gallery.faiss").write_bytes(
            faiss.serialize_index(self._faiss_index).tobytes()
        )
        (folder / "image_paths.json").write_text(
            json.dumps(self._image_paths, ensure_ascii=False), encoding="utf-8"
        )

    @classmethod
    def load(cls, folder: Path) -> "GalleryIndex":
        """Read a saved index. This does not calculate the vectors again."""
        index_file = folder / "gallery.faiss"
        if not index_file.exists():
            raise FileNotFoundError(
                f"There is no index at {index_file}. Run `uv run build_index.py` first."
            )
        stored_bytes = np.frombuffer(index_file.read_bytes(), dtype=np.uint8)
        loaded = cls.__new__(cls)
        loaded._faiss_index = faiss.deserialize_index(stored_bytes)
        loaded._vectors = np.load(folder / "embeddings.npy")
        loaded._image_paths = json.loads(
            (folder / "image_paths.json").read_text(encoding="utf-8")
        )
        return loaded
