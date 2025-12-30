FROM python:3.12-slim

WORKDIR /app

# Install build dependencies for llama-cpp-python
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

RUN pip install uv

COPY pyproject.toml .
RUN uv pip install --system --no-cache -e .

COPY src/ src/
COPY tinyllama-sauron.gguf .
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

EXPOSE 8000 9000

CMD ["./entrypoint.sh"]
