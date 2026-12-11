
from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Kestrel Nova Company Policy Assistant",
    description="An AI-powered assistant for answering employee questions using company policies.",
    version="1.0.0"
)

app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "Application is running"}
