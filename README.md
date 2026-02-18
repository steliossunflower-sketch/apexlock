# ApexLock

Verification layer for LLM outputs. Turns "sounds right" into "prove it."

**Pipeline:** Generate claims → Retrieve evidence → Verify (NLI + plugins) → Score → Prune (φ-triangular) → Receipt

---

## Disclaimer & Usage

ApexLock is an open-source project available on GitHub under the MIT license. You are free to use, modify, and distribute it in any way that suits your needs—including commercial use—without restrictions.

**Ways to use ApexLock (all free):**
- **Self-hosted** — Run on your own infrastructure
- **API** — Integrate via REST endpoints
- **Streamlit UI** — Use the web demo for quick verification
- **Embedded** — Import as a Python library in your projects
- **Docker** — Deploy with containers
- **Model-agnostic** — Works with OpenAI, Anthropic, Ollama, and others

**Support & contributions.** Contributions, feedback, and community support are welcome. If you find ApexLock useful and wish to support its development, you can do so via PayPal.

**Contact:** [stelios.sunflower@gmail.com](mailto:stelios.sunflower@gmail.com) — for support, collaboration, or any inquiries. PayPal support: stelios.sunflower@gmail.com

---

## Features

- Evidence by default (citations + confidence)
- Cross-encoder reranking + NLI verification
- Domain plugins: math, tables, code, PII, date/regex
- φ-triangular pruning: H_n = H_0 × φ^(-n(n+1)/2)
- Signed receipts with revalidate/challenge APIs

## Quick Start

```bash
pip install -e .
export OPENAI_API_KEY=your_key

# API
uvicorn apexlock.api.main:app --port 8000

# Streamlit demo
streamlit run apexlock/ui/app.py --server.port 8501
```

## API

- `POST /verify` — Run full pipeline (question + sources → receipt)
- `GET /health` — Health check
- `POST /receipts` — Push receipt to registry (opt-in)
- `GET /receipts/{id}` — Lookup receipt
- `POST /revalidate` — Revalidate receipt
- `POST /challenge` — Challenge receipt

## Configuration

See `config/default.yaml`. Override via `APEXLOCK_*` env vars.

## Project Structure

```
apexlock/
├── apexlock/          # Package
│   ├── core/          # Pipeline: claims, retrieval, verification, scoring, pruning, receipt
│   ├── adapters/      # LLM, embeddings, NLI adapters
│   ├── plugins/       # PII, date/regex, math
│   ├── api/           # FastAPI service
│   ├── registry/      # Receipt registry
│   ├── ui/            # Streamlit demo
│   └── benchmarks/    # FEVER, calibration
├── config/
├── tests/
├── Dockerfile
└── docker-compose.yml
```

## License

MIT
