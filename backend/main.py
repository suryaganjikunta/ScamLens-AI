from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from scanner import scan

app = FastAPI(title="ScamLens AI")

class ScanRequest(BaseModel):
    message: str = Field(max_length=5000)

    @field_validator("message")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("message is empty")
        return v

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/scan")
def scan_message(req: ScanRequest):
    return scan(req.message)
