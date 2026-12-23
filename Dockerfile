# Muninn image search prototype.
# Build: docker build -t ghcr.io/alexanderslokov/muninn:latest .
FROM python:3.12-slim-trixie

# Pin the uv minor version, so a new uv release cannot change the build without a commit.
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/

LABEL org.opencontainers.image.source="https://github.com/AlexanderSlokov/muninn" \
      org.opencontainers.image.description="Image search engine prototype for a Computer Vision course"

# GRADIO_SERVER_NAME: the container must accept connections from the host, not only from itself.
# HF_HOME: keep the CLIP weights in the data volume, so a new container does not download them again.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" \
    GRADIO_SERVER_NAME=0.0.0.0 \
    GRADIO_SERVER_PORT=7860 \
    HF_HOME=/app/data/huggingface

RUN useradd --create-home --uid 1000 muninn
WORKDIR /app

# Install the dependencies before the source code, so a code change does not reinstall torch.
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev

COPY *.py ./
RUN mkdir -p data indexes && chown -R muninn:muninn /app

USER muninn
VOLUME ["/app/data", "/app/indexes"]
EXPOSE 7860

# The first start downloads Caltech-101 and builds the index. Later starts use the saved index.
CMD ["sh", "-c", "[ -f indexes/clip-vit-b32/gallery.faiss ] || python build_index.py && exec python app.py"]
