# Muninn

Muninn is an image search engine prototype for a Computer Vision course. You give it a query image. It finds the 10 most similar images in a gallery of Caltech-101 images.

Muninn uses CLIP ViT-B/32 to calculate one vector for each image. It uses FAISS to find the vectors with the highest cosine similarity to the vector of the query image. The [specification](docs/references/image-search-engine-spec.md) gives the full requirements.

## Run the prototype with Docker

You need [Docker](https://docs.docker.com/get-docker/). You do not need Python.

1. Start the container:

   ```sh
   docker run --rm -p 7860:7860 \
     -v muninn-data:/app/data \
     -v muninn-indexes:/app/indexes \
     ghcr.io/alexanderslokov/muninn:latest
   ```

2. Wait for the first start to complete. The container downloads Caltech-101 (approximately 130 MB) and the CLIP weights. Then it calculates the vectors of the gallery images. On a CPU, this step can take 10 minutes or more.
3. Open <http://localhost:7860> in your browser.

The two volumes keep the images, the weights, and the index. Later starts use them, so the page opens in a few seconds.

### Use an NVIDIA GPU

The image contains PyTorch with CUDA 12.6. If the host has an NVIDIA GPU and the [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), add `--gpus all`:

```sh
docker run --rm --gpus all -p 7860:7860 \
  -v muninn-data:/app/data \
  -v muninn-indexes:/app/indexes \
  ghcr.io/alexanderslokov/muninn:latest
```

Without `--gpus all`, Muninn uses the CPU.

### Build the image yourself

```sh
docker build -t ghcr.io/alexanderslokov/muninn:latest .
```

To publish the image, log in to the GitHub Container Registry with a token that has the `write:packages` scope, then push:

```sh
echo "$GITHUB_TOKEN" | docker login ghcr.io -u AlexanderSlokov --password-stdin
docker push ghcr.io/alexanderslokov/muninn:latest
```

A new package on GHCR is private. To let other persons pull it without a login, set the package visibility to public on GitHub.

## Try the search

- **Select a sample.** The samples are query images that are not in the gallery. Click one, then click **Search**.
- **Upload an image.** Use a photo of an object from a [Caltech-101 class](https://data.caltech.edu/records/mzrjq-6wc02), for example a camera, a chair, or a motorbike.
- **Change the number of results.** Move the slider to a value from 1 to 50.
- **Read the captions.** Each result shows the cosine similarity and the class of the image. A value near 1 means that the images are very similar.

Some tests that show what CLIP finds:

- Upload a drawing or a cartoon of an object. CLIP often finds photos of the same class.
- Upload an object that is not in Caltech-101. Look at the similarity values. They are lower than the values for a known class.
- Crop or rotate a sample image, then search with it. Compare the results with the results of the original image.

## Run the prototype without Docker

You need [uv](https://docs.astral.sh/uv/getting-started/installation/). uv installs Python 3.12 and the dependencies.

```sh
uv sync
uv run build_index.py   # One time only: download the images and build the index.
uv run app.py           # Open http://localhost:7860
```

To run the tests:

```sh
uv run pytest
```

## Project files

| File | Purpose |
| --- | --- |
| `app.py` | The demo page. |
| `build_index.py` | Downloads Caltech-101 and builds the gallery index. |
| `caltech_split.py` | Keeps 5 images of each class out of the gallery, to use as query images. |
| `extractors.py` | Feature extractors that turn images into vectors. |
| `gallery_index.py` | Cosine search with FAISS, and storage of the index on the disk. |
| `ROADMAP.md`, `BACKLOG.md`, `CHANGELOG.md` | The plan and the history of changes. |
