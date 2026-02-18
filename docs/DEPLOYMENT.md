# ApexLock Deployment Guide

## Self-Hosted Deployment

### Prerequisites

- Python 3.10+
- OpenAI API key (or Anthropic, or local Ollama)

### Quick Start

```bash
cd apexlock
pip install -e .
export OPENAI_API_KEY=your_key
uvicorn apexlock.api.main:app --host 0.0.0.0 --port 8000
```

### Streamlit Demo

```bash
streamlit run apexlock.ui.app --server.port 8501
```

Or with module syntax:

```bash
python -m streamlit run apexlock/ui/app.py --server.port 8501
```

### Docker

```bash
cd apexlock
docker build -t apexlock .
docker run -e OPENAI_API_KEY=your_key -p 8000:8000 apexlock
```

### Docker Compose

```bash
cd apexlock
export OPENAI_API_KEY=your_key
docker-compose up
```

- API: http://localhost:8000
- Streamlit UI: http://localhost:8501

### Configuration

Override via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| OPENAI_API_KEY | - | Required for OpenAI adapter |
| APEXLOCK_LLM_PROVIDER | openai | openai, anthropic, ollama |
| APEXLOCK_LLM_MODEL | gpt-4o-mini | Model name |
| APEXLOCK_REGISTRY_PUSH | false | Enable receipt push to registry |
| APEXLOCK_INSTANCE_ID | default | Instance identifier |
| APEXLOCK_CALLBACK_URL | - | URL for delegated revalidation |
| APEXLOCK_SIGNATURE_KEY | default-dev-key | Receipt signing key |

Config file: `config/default.yaml`

### Receipt Registry (ApexLock-Hosted)

To push receipts to the central registry:

1. Set `APEXLOCK_REGISTRY_PUSH=true`
2. Set `APEXLOCK_CALLBACK_URL` to your instance's revalidate endpoint (e.g. `http://your-host:8000`)
3. Receipts are pushed on each verification (metadata only, no content)
