"""Feature extractors. Each one turns images into L2-normalized vectors."""

from collections.abc import Sequence
from typing import Protocol

import numpy as np
import open_clip
import torch
from numpy.typing import NDArray
from PIL import Image

FloatMatrix = NDArray[np.float32]


class ImageFeatureExtractor(Protocol):
    """The interface that the index and the app need from an extractor."""

    name: str

    def extract(self, images: Sequence[Image.Image]) -> FloatMatrix:
        """Return one L2-normalized row for each image."""
        ...


def select_torch_device() -> torch.device:
    """Use the GPU when it works, because the demo must also run on a CPU.

    Example: `device = select_torch_device()`
    """
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


class ClipExtractor:
    """CLIP ViT-B/32, for semantic similarity.

    Example: `vectors = ClipExtractor(select_torch_device()).extract([image])`
    """

    name = "clip-vit-b32"

    def __init__(self, device: torch.device) -> None:
        self._device = device
        # Half precision decreases GPU load. Many CPUs run it slowly, so a CPU uses fp32.
        self._dtype = torch.float16 if device.type == "cuda" else torch.float32
        # The OpenAI weights were trained with QuickGELU. The plain "ViT-B-32" config
        # uses a different activation and gives worse vectors with these weights.
        model, _, preprocess = open_clip.create_model_and_transforms(
            "ViT-B-32-quickgelu",
            pretrained="openai",
            precision="fp16" if device.type == "cuda" else "fp32",
            device=device,
        )
        self._model = model.eval()
        self._preprocess = preprocess

    @torch.no_grad()
    def extract(self, images: Sequence[Image.Image]) -> FloatMatrix:
        """Return one 512-value row for each image."""
        pixels = torch.stack([self._preprocess(image) for image in images])
        pixels = pixels.to(self._device, dtype=self._dtype)
        vectors = self._model.encode_image(pixels).float()
        vectors = torch.nn.functional.normalize(vectors, dim=-1)
        return vectors.cpu().numpy().astype(np.float32)
