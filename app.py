"""Demo page for image search. Run it with `uv run app.py`."""

import random
from pathlib import Path

import gradio as gr
from PIL import Image

from caltech_split import IMAGE_ROOT, list_labeled_images, split_queries_from_gallery
from extractors import ClipExtractor, ImageFeatureExtractor, select_torch_device
from gallery_index import INDEX_ROOT, GalleryIndex

DEFAULT_K = 10
MAX_K = 50
SAMPLE_COUNT = 12


def find_similar_images(
    query_image: Image.Image | None,
    k: int,
    extractor: ImageFeatureExtractor,
    index: GalleryIndex,
    image_root: Path,
) -> list[tuple[str, str]]:
    """Return (file, caption) pairs in the format that the Gradio gallery needs.

    Example: `find_similar_images(image, 10, extractor, index, IMAGE_ROOT)`
    """
    if query_image is None:
        raise gr.Error("There is no query image. Upload an image or select a sample.")
    query_vector = extractor.extract([query_image.convert("RGB")])
    return [
        (
            str(image_root / match.image_path),
            f"{match.similarity:.3f} · {match.image_path.split('/')[0]}",
        )
        for match in index.search(query_vector, int(k))
    ]


def pick_sample_queries(image_root: Path) -> list[str]:
    """Pick samples from the query images, which are not in the gallery.

    Example: `pick_sample_queries(IMAGE_ROOT)`
    """
    queries = split_queries_from_gallery(list_labeled_images(image_root)).queries
    samples = random.Random(0).sample(queries, SAMPLE_COUNT)
    return [str(image_root / path) for path in samples]


def build_demo_page(
    extractor: ImageFeatureExtractor, index: GalleryIndex, image_root: Path
) -> gr.Blocks:
    """Connect the search function to the page.

    Example: `build_demo_page(extractor, index, IMAGE_ROOT).launch()`
    """

    def run_search(image: Image.Image | None, k: int) -> list[tuple[str, str]]:
        return find_similar_images(image, k, extractor, index, image_root)

    with gr.Blocks(title="Muninn") as page:
        gr.Markdown(
            f"# Muninn\nFind similar images in a gallery of {len(index)} images."
        )
        with gr.Row():
            with gr.Column(scale=1):
                query = gr.Image(type="pil", label="Query image")
                k = gr.Slider(1, MAX_K, DEFAULT_K, step=1, label="Number of results")
                search_button = gr.Button("Search", variant="primary")
                gr.Examples(pick_sample_queries(image_root), query, label="Samples")
            results = gr.Gallery(
                label="Results (cosine similarity)", columns=5, scale=2
            )
        search_button.click(run_search, [query, k], results, api_name="search")
    return page


def main() -> None:
    """Load the saved index and start the local page."""
    index = GalleryIndex.load(INDEX_ROOT / ClipExtractor.name)
    extractor = ClipExtractor(select_torch_device())
    page = build_demo_page(extractor, index, IMAGE_ROOT)
    page.launch(allowed_paths=[str(IMAGE_ROOT)])


if __name__ == "__main__":
    main()
