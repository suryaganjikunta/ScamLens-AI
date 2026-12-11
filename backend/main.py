from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, StrictStr, field_validator
from demo import CASES
from scanner import scan
from security import Guard, ORIGINS

app = FastAPI(title="ScamLens AI")
app.add_middleware(Guard)
if ORIGINS:
    app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

@app.exception_handler(RequestValidationError)
async def invalid(_: Request, __: RequestValidationError):  # never echo the message back
    return JSONResponse({"detail": "Send a JSON object with a non-empty 'message' of up to 5000 characters."}, 422)

class ScanRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    message: StrictStr = Field(max_length=5000)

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
