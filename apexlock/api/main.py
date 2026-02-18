"""
ApexLock FastAPI service.
POST /verify: question + sources -> full pipeline -> receipt
GET /health
POST /receipts: push receipt to registry (opt-in)
GET /receipts/{id}: lookup receipt
POST /revalidate: revalidate receipt
POST /challenge: challenge receipt
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apexlock.api.routes import verify, receipts, revalidate, challenge, revalidate_callback


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(
    title="ApexLock",
    description="Verification layer for LLM outputs",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(verify.router, prefix="/verify", tags=["verify"])
app.include_router(receipts.router, prefix="/receipts", tags=["receipts"])
app.include_router(revalidate.router, prefix="/revalidate", tags=["revalidate"])
app.include_router(revalidate_callback.router, prefix="/revalidate-callback", tags=["revalidate"])
app.include_router(challenge.router, prefix="/challenge", tags=["challenge"])


@app.get("/health")
def health():
    return {"status": "ok", "service": "apexlock"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
