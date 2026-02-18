FROM python:3.11-slim

WORKDIR /app

# Install system deps for transformers/torch
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt pyproject.toml ./
COPY apexlock ./apexlock
COPY config ./config

RUN pip install --no-cache-dir -e .

EXPOSE 8000

ENV APEXLOCK_LLM_PROVIDER=openai
ENV APEXLOCK_LLM_MODEL=gpt-4o-mini

CMD ["uvicorn", "apexlock.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
