# One image, two roles: the API server (default CMD) and the sandboxed renderer
# (`python sandbox.py`, see docker-compose.yml for its isolation settings).
FROM python:3.10-slim

# Cairo/Pango for manim, ffmpeg for video and frames, a minimal LaTeX for MathTex/Tex.
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    pkg-config \
    libcairo2-dev \
    libpango1.0-dev \
    ffmpeg \
    curl \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-science \
    dvisvgm \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements_backend.txt .
RUN pip install --no-cache-dir -r requirements_backend.txt

COPY agent.py backend.py collect_data.py storage.py sandbox.py ./
COPY tests/ tests/

RUN mkdir -p media training_data

EXPOSE 8000

CMD ["uvicorn", "backend:app", "--host", "0.0.0.0", "--port", "8000"]
