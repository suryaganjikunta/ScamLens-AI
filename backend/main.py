from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from demo import CASES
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

@app.get("/api/v1/health")
def health():
    return {"status": "ok"}

@app.get("/api/v1/demo/cases")
def demo_cases():
    return [{"title": f"Sample {i}", "message": c["message"]} for i, c in enumerate(CASES, 1)]

@app.post("/api/v1/analyze/message")
def analyze(req: ScanRequest):
    return scan(req.message)
