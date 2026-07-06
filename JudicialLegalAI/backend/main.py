from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import auth, cases, ai, upload, analytics, reports
from app.core.database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Judicial AI Decision Support System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(cases.router, prefix="/cases", tags=["cases"])
app.include_router(ai.router, prefix="/ai", tags=["ai"])
app.include_router(upload.router, prefix="", tags=["upload"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    return {
        "service": "Judicial AI Decision Support System",
        "status": "ready",
    }
