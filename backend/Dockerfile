FROM python:3.9-slim

WORKDIR /app

# Prevent CUDA & speed up installs
ENV PIP_NO_CACHE_DIR=1
ENV TRANSFORMERS_NO_TORCHVISION=1
ENV TRANSFORMERS_NO_TF=1

COPY requirements.txt .

# 🔥 Force CPU torch index
RUN pip install --upgrade pip && \
    pip install --no-cache-dir \
    --extra-index-url https://download.pytorch.org/whl/cpu \
    -r requirements.txt

RUN pip install pytest pytest-cov


COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
